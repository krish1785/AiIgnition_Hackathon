import numpy as np
import pandas as pd


def extract_bing_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract and normalize features from raw Bing Ads CSV export."""
    df = df.copy()
    df["Channel"] = "bing"
    if "Spend" not in df.columns:
        df["Spend"] = 0
    if "Revenue" not in df.columns:
        df["Revenue"] = 0
    if "TimePeriod" not in df.columns and "Gregorian date" in df.columns:
        df.rename(columns={"Gregorian date": "TimePeriod"}, inplace=True)
    return df


def extract_google_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract and normalize features from raw Google Ads CSV export."""
    df = df.copy()
    df["Channel"] = "google"
    if "metrics_cost_micros" in df.columns:
        df["Spend"] = df["metrics_cost_micros"] / 1_000_000
    elif "Spend" not in df.columns:
        df["Spend"] = 0
    if "metrics_conversions_value" in df.columns:
        df.rename(columns={"metrics_conversions_value": "Revenue"}, inplace=True)
    elif "Revenue" not in df.columns:
        df["Revenue"] = 0
    if "segments_date" in df.columns:
        df.rename(columns={"segments_date": "TimePeriod"}, inplace=True)
    return df


def extract_meta_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract and normalize features from raw Meta Ads CSV export."""
    df = df.copy()
    df["Channel"] = "meta"
    if "spend" in df.columns:
        df.rename(columns={"spend": "Spend"}, inplace=True)
    elif "Spend" not in df.columns:
        df["Spend"] = 0
    if "conversion" in df.columns:
        df["Revenue"] = df["conversion"]
    elif "Revenue" not in df.columns:
        df["Revenue"] = 0
    if "date_start" in df.columns:
        df.rename(columns={"date_start": "TimePeriod"}, inplace=True)
    return df


CHANNEL_EXTRACTORS = {
    "bing": extract_bing_features,
    "google": extract_google_features,
    "meta": extract_meta_features,
}


def process_channel_data(df: pd.DataFrame, channel: str) -> pd.DataFrame:
    """Apply channel-specific feature extraction.
    
    Args:
        df: Raw DataFrame from CSV/Excel upload.
        channel: One of 'google', 'meta', 'bing'.
    
    Returns:
        DataFrame with normalized Spend, Revenue, TimePeriod, Channel columns.
    """
    extractor = CHANNEL_EXTRACTORS.get(channel)
    if not extractor:
        raise ValueError(f"Unsupported channel: {channel}")
    return extractor(df)
