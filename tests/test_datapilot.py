from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import pytest

from src.database import init_db, get_db_connection
from src.data_engine import (
    read_bytes,
    profile_table,
    validate_select_sql,
    execute_sql,
    infer_column_role
)
from src.analytics import detect_outliers, forecast_series
from src.data_cleaner import generate_cleaning_suggestions, apply_recipe
from src.llm_client import get_ai_client
from src.report_builder import generate_report_markdown


def test_database_init():
    # Verify that database schemas compile cleanly
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r["name"] for r in cursor.fetchall()]
    conn.close()
    
    assert "datasets" in tables
    assert "dataset_columns" in tables
    assert "data_quality_issues" in tables
    assert "audit_logs" in tables


def test_file_parsing():
    # Test CSV parsing from bytes
    csv_bytes = b"transaction_id,revenue\nt_1,150.50\nt_2,200.00\nt_3,95.00"
    bundle = read_bytes("test_file.csv", ".csv", csv_bytes)
    assert "test_file" in bundle.tables
    df = bundle.tables["test_file"]
    assert len(df) == 3
    assert "transaction_id" in df.columns
    assert "revenue" in df.columns

    # Test JSON parsing
    json_bytes = b'[{"id": 1, "status": "active"}, {"id": 2, "status": "inactive"}]'
    bundle_json = read_bytes("test_json.json", ".json", json_bytes)
    assert "test_json" in bundle_json.tables
    df_json = bundle_json.tables["test_json"]
    assert len(df_json) == 2


def test_column_role_inference():
    # Test numeric category
    s1 = pd.Series([1, 1, 2, 2, 1, 2, 1, 2], name="role_check")
    role = infer_column_role(s1)
    assert role == "numeric_category"

    # Test simple numeric
    s2 = pd.Series([1.5, 4.2, 9.9, 12.1, 14.2, 99.5, 120.4, 450.0], name="revenue")
    role2 = infer_column_role(s2)
    assert role2 == "numeric"


def test_profiling_calculations():
    df = pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "value": [10.0, 20.0, None, 40.0, 50.0],
        "name": ["A", "B", "C", "D", "E"]
    })
    profile = profile_table(df)
    assert profile["rows"] == 5
    assert profile["columns"] == 3
    assert profile["missing_cells"] == 1
    # Check quality score computation
    assert profile["quality_score"] > 0.0


def test_sql_safety_rules():
    # Valid Select Select check
    ok, msg = validate_select_sql("SELECT * FROM sales_transactions;")
    assert ok is True

    # Check safe mode block on DROP
    ok_drop, msg_drop = validate_select_sql("DROP TABLE sales_transactions;")
    assert ok_drop is False
    assert "Only read-only SELECT/WITH queries are allowed." in msg_drop

    # Check alter block
    ok_alter, msg_alter = validate_select_sql("ALTER TABLE users ADD COLUMN age INT;")
    assert ok_alter is False


def test_data_quality_issues_detection():
    df = pd.DataFrame({
        "email": ["hello@world.com", "invalid-email-pattern", "test@test.net", "hello@world.com"],
        "status": ["active", "active", "active", "active"]
    })
    # Duplicated row
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    suggestions = generate_cleaning_suggestions(df)
    suggestion_types = [s["type"] for s in suggestions]
    
    assert "remove_duplicates" in suggestion_types


def test_transformation_recipe():
    df = pd.DataFrame({
        "value": [10, None, 30, 40],
        "label": ["A", "B", "A", "B"]
    })
    # Step to fill missing value with median
    steps = [
        {"step": 1, "type": "fill_missing", "column": "value", "method": "median"}
    ]
    modified = apply_recipe(df, steps)
    assert modified["value"].isna().sum() == 0
    assert modified.loc[1, "value"] == 30.0  # Median of 10, 30, 40


def test_anomaly_scan():
    # Create simple data series with outlier
    df = pd.DataFrame({
        "metric": [10, 12, 11, 13, 100, 11, 12, 10, 11]
    })
    outliers = detect_outliers(df)
    assert not outliers.empty
    assert 4 in outliers["row_index"].values  # Index 4 has 100 which is outlier


def test_forecast_projections():
    # Build daily series
    dates = pd.date_range(start="2026-06-01", periods=10, freq="D")
    df = pd.DataFrame({
        "date": dates,
        "revenue": [100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 160.0, 170.0, 180.0, 190.0]
    })
    forecast = forecast_series(df, periods=5, date_col="date", metric_col="revenue")
    assert not forecast.empty
    assert len(forecast) == 15  # 10 history + 5 future
    assert forecast.loc[14, "forecast"] > 190.0  # Linear continuation


def test_mock_llm_responses():
    client = get_ai_client()
    assert client.provider == "mock"
    
    # Check mock SQL query generation
    sql = client.generate("Write SQL query for sales transactions")
    assert "select" in sql.lower()
    assert "sales_transactions" in sql.lower()

    # Check mock report generation
    report = client.generate("Write an executive report summary for sales transactions")
    assert "executive analysis report" in report.lower()


def test_report_builder_markdown():
    profile = {
        "quality_score": 92.5,
        "missing_cells": 0,
        "duplicate_rows": 0,
        "columns_profile": [
            {"column": "revenue", "role": "numeric", "missing_pct": 0.0, "unique": 100}
        ]
    }
    kpis = {"total_revenue": 150000.0}
    md = generate_report_markdown("executive", "sales_transactions", pd.DataFrame(), profile, kpis)
    
    assert "executive business summary" in md.lower()
    assert "datapilot ai platform" in md.lower()
    assert "revenue" in md.lower()


def test_query_engine_restricts_external_access_and_result_size(tmp_path):
    import duckdb
    import pytest

    from src.data_engine import execute_sql, open_query_database

    source = tmp_path / "synthetic.csv"
    source.write_text("amount\n42\n")
    with open_query_database({}) as connection:
        assert connection.execute("SELECT current_setting('enable_external_access')").fetchone() == (False,)
        with pytest.raises(duckdb.Error, match="read-only"):
            connection.execute("CREATE TABLE blocked (id INTEGER)")

    rows, status = execute_sql({}, f"SELECT * FROM read_csv_auto('{source.as_posix()}')")
    assert rows is None
    assert "disabled" in status.lower()

    rows, _ = execute_sql({}, "SELECT * FROM range(6000)", limit=6000)
    assert len(rows) == 5000


def test_query_validator_rejects_multiple_statements():
    from src.data_engine import validate_select_sql

    assert validate_select_sql("SELECT 1; SELECT 2")[0] is False
    assert validate_select_sql("WITH t AS (SELECT 1) SELECT * FROM t")[0] is True
