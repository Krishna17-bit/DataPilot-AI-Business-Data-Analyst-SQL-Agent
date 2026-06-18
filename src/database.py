from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

DATABASE_PATH = Path(__file__).resolve().parent.parent / "datapilot.db"


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DATABASE_PATH.parent.mkdir(exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    # Workspaces
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workspaces (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # Datasets
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS datasets (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        file_name TEXT,
        file_type TEXT,
        file_size INTEGER,
        row_count INTEGER,
        column_count INTEGER,
        upload_date TEXT,
        schema_text TEXT,
        quality_score REAL,
        status TEXT,
        error_message TEXT,
        last_analyzed TEXT
    )
    """)

    # Dataset Columns
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dataset_columns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        name TEXT,
        type TEXT,
        missing_count INTEGER,
        missing_pct REAL,
        unique_count INTEGER,
        min_val TEXT,
        max_val TEXT,
        mean_val TEXT,
        median_val TEXT,
        std_val TEXT,
        outlier_count INTEGER,
        suggested_actions TEXT,
        FOREIGN KEY (dataset_id) REFERENCES datasets(id) ON DELETE CASCADE
    )
    """)

    # Data Quality Issues
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS data_quality_issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        issue_type TEXT,
        severity TEXT,
        affected_column TEXT,
        affected_rows INTEGER,
        example_rows TEXT,
        suggested_fix TEXT,
        status TEXT,
        FOREIGN KEY (dataset_id) REFERENCES datasets(id) ON DELETE CASCADE
    )
    """)

    # Saved Queries
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_queries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        name TEXT,
        sql_query TEXT,
        created_at TEXT
    )
    """)

    # SQL Query History
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sql_query_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        sql_query TEXT,
        execution_status TEXT,
        execution_time_ms INTEGER,
        timestamp TEXT
    )
    """)

    # Charts
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS charts (
        id TEXT PRIMARY KEY,
        dataset_id TEXT,
        name TEXT,
        chart_type TEXT,
        config_json TEXT,
        created_at TEXT
    )
    """)

    # Dashboards
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dashboards (
        id TEXT PRIMARY KEY,
        name TEXT,
        layout_json TEXT,
        created_at TEXT
    )
    """)

    # Anomalies
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS anomalies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        metric TEXT,
        date_or_row TEXT,
        value REAL,
        expected_range TEXT,
        severity TEXT,
        method TEXT,
        explanation TEXT,
        timestamp TEXT
    )
    """)

    # Forecasts
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS forecasts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        metric TEXT,
        config_json TEXT,
        forecast_data TEXT,
        timestamp TEXT
    )
    """)

    # Insights
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS insights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        title TEXT,
        description TEXT,
        evidence TEXT,
        confidence TEXT,
        severity TEXT,
        timestamp TEXT
    )
    """)

    # Reports
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        dataset_id TEXT,
        content_markdown TEXT,
        created_at TEXT
    )
    """)

    # Transformations
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transformations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT,
        name TEXT,
        steps_json TEXT,
        created_at TEXT
    )
    """)

    # Connectors
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS connectors (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        auth_config TEXT,
        status TEXT,
        last_sync TEXT,
        risk_level TEXT
    )
    """)

    # Audit Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        operation TEXT,
        input_summary TEXT,
        output_summary TEXT,
        dataset_id TEXT,
        provider TEXT,
        latency_ms INTEGER,
        tokens INTEGER,
        cost REAL,
        status TEXT,
        error_message TEXT
    )
    """)

    # Evaluation Runs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS eval_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        eval_type TEXT,
        results_json TEXT,
        score REAL
    )
    """)

    # Provider Settings
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS provider_settings (
        name TEXT PRIMARY KEY,
        active INTEGER,
        api_key TEXT,
        model TEXT
    )
    """)

    # Add default workspace if empty
    cursor.execute("SELECT count(*) as cnt FROM workspaces")
    if cursor.fetchone()["cnt"] == 0:
        cursor.execute("INSERT INTO workspaces (name, created_at) VALUES (?, ?)", ("Default Workspace", datetime.utcnow().isoformat()))

    conn.commit()
    conn.close()


def log_audit(operation: str, input_summary: str, output_summary: str, dataset_id: str | None = None, provider: str = "mock", latency_ms: int = 0, tokens: int = 0, cost: float = 0.0, status: str = "success", error_message: str | None = None) -> None:
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO audit_logs (timestamp, operation, input_summary, output_summary, dataset_id, provider, latency_ms, tokens, cost, status, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.utcnow().isoformat(),
            operation,
            input_summary,
            output_summary,
            dataset_id,
            provider,
            latency_ms,
            tokens,
            cost,
            status,
            error_message
        ))
        conn.commit()
    except Exception as exc:
        print(f"Failed to log audit: {exc}")
    finally:
        conn.close()
