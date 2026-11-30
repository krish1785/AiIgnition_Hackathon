import json
import os
import sqlite3
import uuid
from datetime import datetime, UTC
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import joblib
import pandas as pd

BASE_DIR = Path(__file__).parent
DB_DIR = BASE_DIR/"db"
MODELS_DIR = BASE_DIR / "saved_models"
DB_PATH = DB_DIR/"adpulse.db"

def _ensure_dirs():
    DB_DIR.mkdir(exist_ok=True)
    MODELS_DIR.mkdir(exist_ok=True)

def _get_conn() -> sqlite3.Connection:
    _ensure_dirs()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS datasets (
            id TEXT PRIMARY KEY,
            channel TEXT NOT NULL,
            filename TEXT,
            upload_timestamp TEXT NOT NULL,
            row_count INTEGER
        );
        
        CREATE TABLE IF NOT EXISTS trained_models (
            id TEXT PRIMARY KEY,
            job_id TEXT,
            channel TEXT NOT NULL,
            model_type TEXT,
            metrics_json TEXT,
            trained_at TEXT NOT NULL,
            model_path TEXT NOT NULL
        );
    """)
    conn.commit()
    conn.close()


def save_dataset_metadata(
    channel: str, filename: str, row_count: int
) -> str:
    dataset_id = str(uuid.uuid4())
    conn = _get_conn()
    conn.execute(
        "INSERT INTO datasets (id, channel, filename, upload_timestamp, row_count) VALUES (?, ?, ?, ?, ?)",
        (dataset_id, channel, filename, datetime.now(UTC).isoformat(), row_count),
    )
    conn.commit()
    conn.close()
    return dataset_id


def save_model(
    channel: str,
    model_dict: Dict[str, Any],
    job_id: str,
    metrics: Dict[str, Any],
) -> str:
    _ensure_dirs()
    model_id = str(uuid.uuid4())
    model_filename = f"{channel}_{job_id}.joblib"
    model_path = MODELS_DIR/model_filename
    
    joblib.dump(model_dict, str(model_path))
    
    conn = _get_conn()
    conn.execute(
        "INSERT INTO trained_models (id, job_id, channel, model_type, metrics_json, trained_at, model_path) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            model_id,
            job_id,
            channel,
            model_dict.get("type", "unknown"),
            json.dumps(metrics),
            datetime.now(UTC).isoformat(),
            str(model_path),
        ),
    )
    conn.commit()
    conn.close()
    return model_id


def load_latest_models() -> Dict[str, Dict[str, Any]]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT channel, model_path FROM trained_models ORDER BY trained_at DESC"
    ).fetchall()
    conn.close()
    
    models = {}
    for row in rows:
        channel = row["channel"]
        if channel in models:
            continue  
        model_path = row["model_path"]
        if os.path.exists(model_path):
            try:
                models[channel] = joblib.load(model_path)
            except Exception:
                pass
    return models


def save_historical_data(channel: str, df: pd.DataFrame, job_id: str):
    _ensure_dirs()
    path = DB_DIR/f"historical_{channel}_{job_id}.parquet"
    df.to_parquet(str(path), index=False)

def load_historical_data() -> Dict[str, pd.DataFrame]:
    _ensure_dirs()
    data = {}
    for channel in ["google", "meta", "bing"]:
        path = DB_DIR/f"historical_{channel}.parquet"
        if path.exists():
            try:
                data[channel] = pd.read_parquet(str(path))
            except Exception:
                pass
    return data


def load_workspace(job_id: str) -> Tuple[Dict[str, Any], Dict[str, pd.DataFrame]]:
    _ensure_dirs()
    conn = _get_conn()
    rows = conn.execute(
        "SELECT channel, model_path FROM trained_models WHERE job_id = ?",
        (job_id,)
    ).fetchall()
    conn.close()

    models = {}
    hist_data = {}
    
    for row in rows:
        channel = row["channel"]
        model_path = row["model_path"]
        if os.path.exists(model_path):
            try:
                models[channel] = joblib.load(model_path)
            except Exception:
                pass
        hist_path = DB_DIR/f"historical_{channel}_{job_id}.parquet"
        if hist_path.exists():
            try:
                hist_data[channel] = pd.read_parquet(str(hist_path))
            except Exception:
                pass
    return models, hist_data


def get_all_datasets() -> List[Dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT id, ilchannel, fename, upload_timestamp, row_count FROM datasets ORDER BY upload_timestamp DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_all_models_metadata() -> List[Dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT id, job_id, channel, model_type, metrics_json, trained_at FROM trained_models ORDER BY trained_at DESC"
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        d = dict(row)
        d["metrics"] = json.loads(d.pop("metrics_json", "{}"))
        result.append(d)
    return result
