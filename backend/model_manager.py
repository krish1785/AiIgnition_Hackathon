import asyncio
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm
from prophet import Prophet
from sklearn.metrics import r2_score


def select_model_type(total_rows: int) -> str:
    return "prophet" if total_rows > 10_000 else "quantreg"


def _train_prophet(train_df: pd.DataFrame, test_df: pd.DataFrame) -> Dict[str, Any]:
    model = Prophet(
        growth="linear",
        seasonality_mode="multiplicative",
        changepoint_prior_scale=0.05,
        interval_width=0.80,
        weekly_seasonality=False,
        daily_seasonality=False,
        yearly_seasonality=True,
    )

    model.add_country_holidays(country_name="US")
    model.fit(train_df)

    forecast = model.predict(test_df)
    y_pred = forecast["yhat"].values

    from prophet.utilities import regressor_coefficients
    coef_df = regressor_coefficients(model)
    beta = coef_df.loc[coef_df["regressor"] == "spend", "coef"].values[0]

    return {
        "type": "prophet",
        "model": model,
        "beta": beta,
        "y_pred": y_pred,
    }

def _train_quantreg(
    df_weekly: pd.DataFrame, split_idx: int, train_df: pd.DataFrame
) -> Dict[str, Any]:
    df_weekly = df_weekly.copy()
    df_weekly["trend_idx"] = np.arange(len(df_weekly))
    df_weekly["sin_year"] = np.sin(2 * np.pi * df_weekly["ds"].dt.dayofyear / 365.25)
    df_weekly["cos_year"] = np.cos(2 * np.pi * df_weekly["ds"].dt.dayofyear / 365.25)
    
    feature_cols = ["spend", "trend_idx", "sin_year", "cos_year"]
    X = sm.add_constant(df_weekly[feature_cols])
    X_train = X.iloc[:split_idx]
    X_test = X.iloc[split_idx:]
    y_train = train_df["y"]
    
    mod_50 = sm.QuantReg(y_train, X_train).fit(q=0.5, max_iter=2500)
    mod_10 = sm.QuantReg(y_train, X_train).fit(q=0.1, max_iter=2500)
    
    y_pred = mod_50.predict(X_test).values
    beta = mod_50.params["spend"]
    
    return {
        "type": "quantreg",
        "mod_50": mod_50,
        "mod_10": mod_10,
        "beta": beta,
        "last_trend_idx": df_weekly["trend_idx"].max(),
        "y_pred": y_pred,
    }


def train_channel(
    df_channel: pd.DataFrame, model_type: str
) -> Tuple[Dict[str, Any], pd.DataFrame, np.ndarray, np.ndarray]:
    df_ch = df_channel.copy()
    df_ch.rename(
        columns={"TimePeriod": "ds", "Spend": "spend", "Revenue": "y"},
        inplace=True,
    )
    
    df_weekly = (
        df_ch.resample("W-MON", on="ds")
        .agg({"y": "sum", "spend": "sum"})
        .reset_index()
    )
    df_weekly = df_weekly.sort_values("ds").reset_index(drop=True)
    
    split_idx = int(len(df_weekly) * 0.8)
    train_slice = df_weekly.iloc[:split_idx].copy()
    test_slice = df_weekly.iloc[split_idx:].copy()
    y_test = test_slice["y"].values
    
    if model_type == "prophet":
        model_info = _train_prophet(train_slice, test_slice)
    else:
        model_info = _train_quantreg(df_weekly, split_idx, train_slice)
    
    y_pred = model_info.pop("y_pred")
    return model_info, df_weekly, y_test, y_pred


async def train_all_channels(
    master_df: pd.DataFrame,
    progress_callback: Optional[Callable[[int], None]] = None,
) -> Tuple[Dict[str, Dict], Dict[str, pd.DataFrame], Dict[str, Any]]:
    channels = master_df["Channel"].unique().tolist()
    total_rows = len(master_df)
    model_type = select_model_type(total_rows)
    
    trained_models = {}
    historical_data = {}
    all_y_test = []
    all_y_pred = []
    
    total_steps = len(channels) * 10
    completed_steps = 0
    
    for channel in channels:
        df_ch = master_df[master_df["Channel"] == channel].copy()
        
        for _ in range(5):
            await asyncio.sleep(0.4)
            completed_steps += 1
            if progress_callback:
                progress_callback(int((completed_steps / total_steps) * 100))
        
        model_info, weekly_df, y_test, y_pred = train_channel(df_ch, model_type)
        
        trained_models[channel] = model_info
        historical_data[channel] = weekly_df
        all_y_test.append(y_test)
        all_y_pred.append(y_pred)
        
        for _ in range(5):
            await asyncio.sleep(0.2)
            completed_steps += 1
            if progress_callback:
                progress_callback(int((completed_steps / total_steps) * 100))
    
    combined_y_test = np.concatenate(all_y_test)
    combined_y_pred = np.concatenate(all_y_pred)
    overall_r2 = r2_score(combined_y_test, combined_y_pred)
    
    results = {
        "accuracy": float(overall_r2),
        "model_type": model_type,
        "total_rows": total_rows,
        "channels_trained": channels,
    }
    
    return trained_models, historical_data, results


def forecast_channel(
    model_info: Dict[str, Any],
    hist_df: pd.DataFrame,
    weeks_to_predict: int,
    budget_modifier: float = 0.0,
) -> Dict[str, Any]:
    avg_weekly_spend = hist_df["spend"].tail(4).mean()
    future_weekly_spend = avg_weekly_spend * (1 + budget_modifier / 100.0)
    
    last_date = hist_df["ds"].max()
    future_dates = [
        last_date + pd.Timedelta(weeks=i) for i in range(1, weeks_to_predict + 1)
    ]
    df_future = pd.DataFrame(
        {"ds": future_dates, "spend": [future_weekly_spend] * weeks_to_predict}
    )
    
    if model_info["type"] == "prophet":
        model = model_info["model"]
        fcst = model.predict(df_future)
        pred_median = fcst["yhat"].sum()
        pred_10pc = fcst["yhat_lower"].sum()
    else:
        start_idx = model_info["last_trend_idx"] + 1
        df_future["trend_idx"] = np.arange(start_idx, start_idx + weeks_to_predict)
        df_future["sin_year"] = np.sin(
            2 * np.pi * df_future["ds"].dt.dayofyear/365.25
        )
        df_future["cos_year"] = np.cos(
            2 * np.pi * df_future["ds"].dt.dayofyear/365.25
        )
        feature_cols = ["spend", "trend_idx", "sin_year", "cos_year"]
        X_future = sm.add_constant(df_future[feature_cols] , has_constant="add")
        pred_median_arr = np.clip(model_info["mod_50"].predict(X_future).values, 0, None)
        pred_10pc_arr = np.clip(model_info["mod_10"].predict(X_future).values, 0, None)
        pred_median = pred_median_arr.sum()
        pred_10pc = pred_10pc_arr.sum()
    
    implied_std = (
        (pred_median - pred_10pc) / 1.282
        if (pred_median - pred_10pc) > 0
        else 1.0
    )
    if implied_std < 1.0:
        implied_std = 1.0
    
    x_vals = np.linspace(
        pred_median - 3*implied_std, pred_median + 3*implied_std, 50
    )
    y_vals = (
        (1 / (implied_std * np.sqrt(2 * np.pi)))
        * np.exp(-0.5 * ((x_vals - pred_median) / implied_std) ** 2)
    )
    y_vals_normalized = y_vals/np.sum(y_vals)
    curve_data = [
        {"revenue": round(float(x), 2), "probability": round(float(y)*100 ,2)}
        for x, y in zip(x_vals, y_vals_normalized)
    ]
    
    return {
        "median_revenue": float(pred_median),
        "lower_bound_revenue": float(pred_10pc),
        "beta_weight": float(model_info["beta"]),
        "implied_std": float(implied_std),
        "curve": curve_data,
        "future_spend": float(future_weekly_spend * weeks_to_predict),
    }
