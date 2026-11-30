import os
import json
import traceback
import uuid
import warnings
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import google.genai as genai
from dotenv import load_dotenv

from schemas import ForecastRequest, InterpretRequest
from data_ingestion import ingest_channels
from model_manager import train_all_channels, forecast_channel
from persistence import (
    init_db,
    save_dataset_metadata,
    save_model,
    load_latest_models,
    save_historical_data,
    load_historical_data,
    load_workspace,
    get_all_datasets,
    get_all_models_metadata,
)

warnings.filterwarnings("ignore")
load_dotenv("../.env")

app = FastAPI(title="AdPulse Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# In-memory state (populated on startup from persistence layer)
# ---------------------------------------------------------------------------
trained_models: Dict[str, Any] = {}
historical_data: Dict[str, pd.DataFrame] = {}
training_jobs: Dict[str, Dict[str, Any]] = {}

# ---------------------------------------------------------------------------
# Startup — initialize DB and load persisted models
# ---------------------------------------------------------------------------
@app.on_event("startup")
async def startup():
    init_db()
    global trained_models, historical_data
    trained_models.update(load_latest_models())
    historical_data.update(load_historical_data())
    loaded_channels = list(trained_models.keys())
    if loaded_channels:
        print(f"Loaded persisted models for: {loaded_channels}")
    else:
        print("No persisted models found — upload data to train.")


# ---------------------------------------------------------------------------
# Background training task
# ---------------------------------------------------------------------------
async def background_training_task(job_id: str, master_df: pd.DataFrame, channel_file_info: Dict):
    global trained_models, historical_data
    training_jobs[job_id]["status"] = "Training"
    try:
        def progress_callback(pct: int):
            training_jobs[job_id]["progress"] = pct

        models, hist_data, results = await train_all_channels(
            master_df, progress_callback
        )

        # Update in-memory state
        trained_models.update(models)
        historical_data.update(hist_data)

        # Persist models and historical data
        metrics = {"accuracy": results["accuracy"]}
        for channel, model_dict in models.items():
            save_model(channel, model_dict, job_id, metrics)
            save_historical_data(channel, hist_data[channel], job_id)

        # Persist dataset metadata
        for channel, info in channel_file_info.items():
            save_dataset_metadata(channel, info["filename"], info["rows"])

        training_jobs[job_id].update({
            "status": "Success",
            "progress": 100,
            "metrics": metrics,
            "model_type": results["model_type"],
            "total_rows": results["total_rows"],
            "channels_trained": results["channels_trained"],
        })

    except Exception as exc:
        traceback.print_exc()
        print(f"Training error: {exc}")
        training_jobs[job_id]["status"] = "Failed"
        training_jobs[job_id]["error"] = str(exc)


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/upload-and-train")
async def upload_and_train(
    background_tasks: BackgroundTasks,
    bing_file: Optional[UploadFile] = File(None),
    google_file: Optional[UploadFile] = File(None),
    meta_file: Optional[UploadFile] = File(None),
):
    files = {}
    channel_file_info = {}
    
    for key, upload in [("bing", bing_file), ("google", google_file), ("meta", meta_file)]:
        if upload is not None and upload.filename:
            content = await upload.read()
            if len(content) > 0:
                files[key] = (content, upload.filename)
    
    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one dataset file must be provided."
        )

    master_df, active_channels = ingest_channels(files)

    for channel in active_channels:
        content, filename = files[channel]
        from data_ingestion import read_upload
        df_temp = read_upload(content, filename)
        channel_file_info[channel] = {
            "filename": filename,
            "rows": len(df_temp),
        }

    job_id = str(uuid.uuid4())
    training_jobs[job_id] = {
        "job_id": job_id,
        "status": "Pending",
        "progress": 0,
    }
    background_tasks.add_task(
        background_training_task, job_id, master_df, channel_file_info
    )

    return {
        "status": "Started",
        "job_id": job_id,
        "datasets": channel_file_info,
        "master_rows": len(master_df),
        "channels": active_channels,
    }


@app.get("/api/status/{job_id}")
async def get_training_status(job_id: str):
    if job_id not in training_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return training_jobs[job_id]


@app.post("/api/forecast")
async def get_forecast(req: ForecastRequest):
    if req.job_id:
        models, history = load_workspace(req.job_id)
        if not models:
            raise HTTPException(status_code=404, detail="Workspace models not found")
    else:
        models = trained_models
        history = historical_data

    if not models:
        return {"error": "Models not trained yet."}

    weeks_to_predict = max(1, req.horizon_days // 7)
    results = {}

    for channel in ["google", "meta", "bing"]:
        if channel not in history or channel not in models:
            continue
        modifier = req.budget_modifiers.get(channel, 0.0)
        results[channel] = forecast_channel(
            models[channel],
            history[channel],
            weeks_to_predict,
            modifier,
        )

    return results


@app.post("/api/interpret")
async def interpret_results(req: InterpretRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "markdown": "### AI Insights Unavailable\n\nGEMINI_API_KEY not found in environment variables."
        }

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert marketing data scientist. Below is the output of a forecasting model for a {req.payload.get('horizon_days', 30)}-day period.
It includes the predicted median revenue, a conservative 10% lower bound, and the spend coefficient (beta weight, representing marginal return on ad spend).

Data Payload:
{json.dumps(req.payload.get('metrics', {}), indent=2)}

Please provide a clean Markdown executive summary diagnosing channel efficiency, budget optimization strategies based on the coefficients, and operational risk mitigation. Keep it concise, actionable, and professional. Do NOT use any code blocks. Focus heavily on actionable financial and strategic recommendations based on the provided metrics.
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return {"markdown": response.text}
    except Exception as exc:
        print(f"LLM Error: {exc}")
        return {
            "markdown": "### AI Insights Unavailable\n\nAn error occurred while communicating with the LLM API."
        }


@app.get("/api/models")
async def list_models():
    return get_all_models_metadata()


@app.get("/api/workspaces")
async def list_workspaces():
    models = get_all_models_metadata()
    workspaces_map = {}
    
    for m in models:
        job_id = m.get("job_id")
        if not job_id:
            continue
            
        if job_id not in workspaces_map:
            workspaces_map[job_id] = {
                "job_id": job_id,
                "trained_at": m.get("trained_at"),
                "channels": [],
                "metrics": m.get("metrics", {})
            }
        if m.get("channel") not in workspaces_map[job_id]["channels"]:
            workspaces_map[job_id]["channels"].append(m.get("channel"))
            
    workspaces = list(workspaces_map.values())
    workspaces.sort(key=lambda x: x["trained_at"], reverse=True)
    return workspaces


@app.get("/api/datasets")
async def list_datasets():
    return get_all_datasets()
