from __future__ import annotations

import os
import json
import sqlite3
from typing import Any, Dict, List
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd

from src.database import get_db_connection, log_audit, init_db
from src.data_engine import (
    read_bytes,
    profile_table,
    execute_sql,
    validate_select_sql
)
from src.analytics import detect_outliers, forecast_series, kpi_summary
from src.data_cleaner import generate_cleaning_suggestions
from src.llm_client import get_ai_client

init_db()

app = FastAPI(
    title="DataPilot AI REST API",
    description="Backend service API endpoints for DataPilot AI - BI operations workspace.",
    version="1.0.0"
)

# Enable CORS for standard web apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Input schemas
class QueryRequest(BaseModel):
    sql: str


class NLQueryRequest(BaseModel):
    question: str


class ForecastRequest(BaseModel):
    date_column: str
    metric_column: str
    horizon: int = 30


class ConnectionTestRequest(BaseModel):
    auth_config: Dict[str, Any]


# API Routes
@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat(), "ready": True}


@app.get("/api/datasets")
def list_datasets():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        rows = cursor.execute("SELECT * FROM datasets").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.post("/api/datasets/upload")
def upload_dataset(file: UploadFile = File(...)):
    name = file.filename
    suffix = os.path.splitext(name)[1].lower()
    data = file.file.read()

    try:
        bundle = read_bytes(name, suffix, data)
        # We will save the first table of the bundle
        if not bundle.tables:
            raise HTTPException(status_code=400, detail="No valid table parsed from upload.")

        ds_id = list(bundle.tables.keys())[0]
        df = bundle.tables[ds_id]

        rows = len(df)
        cols = len(df.columns)

        # Compute profile to store quality score
        profile = profile_table(df)
        q_score = profile["quality_score"]

        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if exists
        cursor.execute("SELECT id FROM datasets WHERE id = ?", (ds_id,))
        exists = cursor.fetchone()

        if exists:
            # Overwrite or modify name
            ds_id = f"{ds_id}_{int(datetime.utcnow().timestamp())}"

        cursor.execute("""
        INSERT INTO datasets (id, name, file_name, file_type, file_size, row_count, column_count, upload_date, schema_text, quality_score, status, error_message, last_analyzed)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ds_id,
            os.path.splitext(name)[0],
            name,
            suffix.replace(".", "").upper(),
            len(data),
            rows,
            cols,
            datetime.utcnow().isoformat(),
            f"Table {ds_id} with columns: {', '.join(df.columns)}",
            q_score,
            "completed",
            "",
            datetime.utcnow().isoformat()
        ))
        conn.commit()

        log_audit(
            operation="api_upload_dataset",
            input_summary=f"Uploaded {name} ({len(data)} bytes)",
            output_summary=f"Successfully registered dataset ID: {ds_id}",
            dataset_id=ds_id
        )

        return {"dataset_id": ds_id, "rows": rows, "columns": cols, "quality_score": q_score}

    except Exception as exc:
        log_audit(
            operation="api_upload_dataset",
            input_summary=f"Failed upload: {name}",
            output_summary=str(exc),
            status="failed",
            error_message=str(exc)
        )
        raise HTTPException(status_code=500, detail=f"File parsing error: {exc}")
    finally:
        if 'conn' in locals():
            conn.close()


@app.get("/api/datasets/{ds_id}")
def get_dataset(ds_id: str):
    conn = get_db_connection()
    try:
        row = conn.cursor().execute("SELECT * FROM datasets WHERE id = ?", (ds_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Dataset not found.")
        return dict(row)
    finally:
        conn.close()


@app.delete("/api/datasets/{ds_id}")
def delete_dataset(ds_id: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM datasets WHERE id = ?", (ds_id,))
        cursor.execute("DELETE FROM dataset_columns WHERE dataset_id = ?", (ds_id,))
        cursor.execute("DELETE FROM data_quality_issues WHERE dataset_id = ?", (ds_id,))
        conn.commit()
        log_audit("api_delete_dataset", f"Deleted dataset: {ds_id}", "Success")
        return {"status": "success", "message": f"Dataset {ds_id} removed."}
    finally:
        conn.close()


@app.post("/api/datasets/{ds_id}/query")
def query_dataset(ds_id: str, req: QueryRequest):
    # To run a query, we need to load the dataset dataframe from sample or mock tables
    # For a real database, we would query the registered table
    # Let's mock the dataframe reading and run execute_sql
    # Since we seed the sample CSVs, we can read the CSV from sample_data folder
    csv_path = Path("sample_data") / "sales_transactions.csv"
    if "customer_accounts" in ds_id:
        csv_path = Path("sample_data") / "customer_accounts.csv"
    elif "inventory_snapshot" in ds_id:
        csv_path = Path("sample_data") / "inventory_snapshot.csv"

    if not csv_path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset files not found locally.")

    df = pd.read_csv(csv_path)
    tables = {ds_id: df}

    start_t = datetime.utcnow()
    result, status_msg = execute_sql(tables, req.sql)
    latency = int((datetime.utcnow() - start_t).total_seconds() * 1000)

    # Save to history
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO sql_query_history (dataset_id, sql_query, execution_status, execution_time_ms, timestamp)
        VALUES (?, ?, ?, ?, ?)
        """, (ds_id, req.sql, "success" if result is not None else "failed", latency, datetime.utcnow().isoformat()))
        conn.commit()
    finally:
        conn.close()

    log_audit(
        operation="api_run_sql",
        input_summary=req.sql[:200],
        output_summary=status_msg,
        dataset_id=ds_id,
        latency_ms=latency
    )

    if result is None:
        raise HTTPException(status_code=400, detail=status_msg)

    return {
        "status": "success",
        "rows_returned": len(result),
        "columns": list(result.columns),
        "data": result.head(100).replace({pd.NA: None, float("nan"): None}).to_dict(orient="records")
    }


@app.post("/api/datasets/{ds_id}/nl-query")
def nl_query_dataset(ds_id: str, req: NLQueryRequest):
    # Retrieve metadata schema context
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        row = cursor.execute("SELECT schema_text FROM datasets WHERE id = ?", (ds_id,)).fetchone()
        schema = row["schema_text"] if row else ""
    finally:
        conn.close()

    client = get_ai_client()
    prompt = f"User asks: {req.question}. SQL schema context: {schema}. Generate a read-only SQL query."
    sql_draft = client.generate(prompt, fallback=f"SELECT * FROM {ds_id} LIMIT 10;")

    return {
        "question": req.question,
        "generated_sql": sql_draft,
        "warning": "Ensure query checks SELECT-only safety before execution."
    }


@app.post("/api/datasets/{ds_id}/quality-check")
def quality_check_dataset(ds_id: str):
    csv_path = Path("sample_data") / "sales_transactions.csv"
    if "customer_accounts" in ds_id:
        csv_path = Path("sample_data") / "customer_accounts.csv"
    elif "inventory_snapshot" in ds_id:
        csv_path = Path("sample_data") / "inventory_snapshot.csv"

    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Dataset files not found.")

    df = pd.read_csv(csv_path)
    issues = generate_cleaning_suggestions(df)

    return {"dataset_id": ds_id, "quality_issues_detected": len(issues), "issues": issues}


@app.get("/api/runs")
@app.get("/api/audit-logs")
def get_audit_logs():
    conn = get_db_connection()
    try:
        rows = conn.cursor().execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 100").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/evals")
def get_evals():
    conn = get_db_connection()
    try:
        rows = conn.cursor().execute("SELECT * FROM eval_runs ORDER BY timestamp DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
