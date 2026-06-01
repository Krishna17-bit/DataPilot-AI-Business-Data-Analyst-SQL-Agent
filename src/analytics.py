from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

from src.data_engine import infer_column_role


def numeric_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]


def categorical_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if infer_column_role(df[c]) in {"category", "numeric_category"}]


def datetime_columns(df: pd.DataFrame) -> list[str]:
    cols = []
    for c in df.columns:
        if infer_column_role(df[c]) == "datetime":
            cols.append(c)
    return cols


def kpi_summary(df: pd.DataFrame) -> dict[str, Any]:
    nums = numeric_columns(df)
    cats = categorical_columns(df)
    dates = datetime_columns(df)
    summary: dict[str, Any] = {
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_columns": len(nums),
        "categorical_columns": len(cats),
        "datetime_columns": len(dates),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
    }
    for keyword in ["revenue", "sales", "amount", "profit", "cost", "quantity", "score"]:
        matches = [c for c in nums if keyword in c.lower()]
        if matches:
            col = matches[0]
            vals = pd.to_numeric(df[col], errors="coerce")
            summary[f"total_{col}"] = round(float(vals.sum()), 2)
            summary[f"avg_{col}"] = round(float(vals.mean()), 2)
    return summary


def detect_outliers(df: pd.DataFrame, max_rows: int = 500) -> pd.DataFrame:
    rows = []
    for col in numeric_columns(df):
        vals = pd.to_numeric(df[col], errors="coerce")
        clean = vals.dropna()
        if len(clean) < 8:
            continue
        q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (vals < lower) | (vals > upper)
        z = (vals - clean.mean()) / (clean.std() if clean.std() else 1)
        for idx in df.index[mask.fillna(False)][:max_rows]:
            rows.append({
                "row_index": int(idx),
                "column": col,
                "value": vals.loc[idx],
                "iqr_lower": round(float(lower), 4),
                "iqr_upper": round(float(upper), 4),
                "z_score": round(float(z.loc[idx]), 3) if pd.notna(z.loc[idx]) else None,
                "severity": "High" if abs(float(z.loc[idx])) >= 3 else "Medium" if pd.notna(z.loc[idx]) else "Medium",
            })
    return pd.DataFrame(rows)


def correlation_pairs(df: pd.DataFrame, threshold: float = 0.55) -> pd.DataFrame:
    nums = numeric_columns(df)
    if len(nums) < 2:
        return pd.DataFrame(columns=["column_a", "column_b", "correlation", "strength"])
    corr = df[nums].corr(numeric_only=True)
    rows = []
    for i, a in enumerate(nums):
        for b in nums[i+1:]:
            val = corr.loc[a, b]
            if pd.notna(val) and abs(val) >= threshold:
                rows.append({"column_a": a, "column_b": b, "correlation": round(float(val), 3), "strength": "Strong" if abs(val) >= .75 else "Moderate"})
    return pd.DataFrame(rows).sort_values("correlation", key=lambda s: s.abs(), ascending=False) if rows else pd.DataFrame(columns=["column_a", "column_b", "correlation", "strength"])


def segment_analysis(df: pd.DataFrame, metric: str | None = None, group_col: str | None = None) -> pd.DataFrame:
    nums = numeric_columns(df)
    cats = categorical_columns(df)
    if not nums or not cats:
        return pd.DataFrame()
    metric = metric if metric in nums else next((c for c in nums if any(k in c.lower() for k in ["revenue", "amount", "profit", "sales"])), nums[0])
    group_col = group_col if group_col in cats else cats[0]
    out = df.groupby(group_col, dropna=False)[metric].agg(["count", "sum", "mean", "median"]).reset_index()
    out = out.rename(columns={"sum": f"total_{metric}", "mean": f"avg_{metric}", "median": f"median_{metric}"})
    return out.sort_values(f"total_{metric}", ascending=False)


def time_series_frame(df: pd.DataFrame, date_col: str | None = None, metric_col: str | None = None) -> tuple[pd.DataFrame, str, str] | tuple[None, None, None]:
    dates = datetime_columns(df)
    nums = numeric_columns(df)
    if not dates or not nums:
        return None, None, None
    date_col = date_col if date_col in dates else dates[0]
    metric_col = metric_col if metric_col in nums else next((c for c in nums if any(k in c.lower() for k in ["revenue", "amount", "sales", "profit"])), nums[0])
    temp = df[[date_col, metric_col]].copy()
    temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
    temp[metric_col] = pd.to_numeric(temp[metric_col], errors="coerce")
    temp = temp.dropna()
    if temp.empty:
        return None, None, None
    daily = temp.groupby(date_col)[metric_col].sum().reset_index().sort_values(date_col)
    return daily, date_col, metric_col


def forecast_series(df: pd.DataFrame, periods: int = 30, date_col: str | None = None, metric_col: str | None = None) -> pd.DataFrame:
    ts, date_col, metric_col = time_series_frame(df, date_col, metric_col)
    if ts is None or len(ts) < 8:
        return pd.DataFrame()
    x = np.arange(len(ts)).reshape(-1, 1)
    y = ts[metric_col].values
    model = LinearRegression().fit(x, y)
    future_idx = np.arange(len(ts), len(ts) + periods).reshape(-1, 1)
    preds = model.predict(future_idx)
    last_date = pd.to_datetime(ts[date_col]).max()
    future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=periods, freq="D")
    hist = ts.rename(columns={date_col: "date", metric_col: "actual"})
    hist["forecast"] = np.nan
    fut = pd.DataFrame({"date": future_dates, "actual": np.nan, "forecast": np.maximum(preds, 0)})
    return pd.concat([hist, fut], ignore_index=True)


def cluster_segments(df: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    nums = numeric_columns(df)
    if len(nums) < 2 or len(df) < k * 4:
        return pd.DataFrame()
    use = nums[:8]
    temp = df[use].apply(pd.to_numeric, errors="coerce").fillna(df[use].median(numeric_only=True))
    scaler = StandardScaler()
    x = scaler.fit_transform(temp)
    k = min(k, max(2, len(df)//8))
    model = KMeans(n_clusters=k, random_state=7, n_init=10)
    labels = model.fit_predict(x)
    out = df.copy()
    out["ai_segment"] = labels
    rows = []
    for seg, group in out.groupby("ai_segment"):
        item = {"ai_segment": int(seg), "rows": len(group)}
        for col in use[:5]:
            item[f"avg_{col}"] = round(float(pd.to_numeric(group[col], errors="coerce").mean()), 3)
        rows.append(item)
    return pd.DataFrame(rows).sort_values("rows", ascending=False)
