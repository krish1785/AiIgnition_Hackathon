from io import BytesIO
from typing import Dict, List, Optional, Tuple
import pandas as pd
from fastapi import HTTPException
from feature_engineering import process_channel_data


def read_upload(content: bytes, filename: str) -> pd.DataFrame:
    if filename.endswith(".csv"):
        return pd.read_csv(BytesIO(content))
    elif filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(BytesIO(content))
    else:
        raise ValueError(f"Unsupported file format: {filename}")


def ingest_channels(
    files: Dict[str, Optional[Tuple[bytes, str]]]
) -> Tuple[pd.DataFrame, List[str]]:
    frames = []
    active_channels = []
    
    for channel in ["google", "meta", "bing"]:
        file_info = files.get(channel)
        if file_info is None:
            continue
        content, filename = file_info
        if len(content) == 0:
            continue
        try:
            df = read_upload(content, filename)
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to parse {channel} file '{filename}': {exc}"
            )
        
        df = process_channel_data(df, channel)
        frames.append(df)
        active_channels.append(channel)
    
    if not frames:
        raise HTTPException(
            status_code=400,
            detail="At least one dataset file must be provided."
        )
    
    master = pd.concat(frames, ignore_index=True)
    
    for col in ("Spend", "Revenue"):
        if col in master.columns:
            master[col] = pd.to_numeric(master[col], errors="coerce").fillna(0)
    
    if "TimePeriod" in master.columns:
        master["TimePeriod"] = pd.to_datetime(master["TimePeriod"], errors="coerce")
    
    return master, active_channels
