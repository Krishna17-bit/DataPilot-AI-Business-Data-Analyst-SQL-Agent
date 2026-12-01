from __future__ import annotations

import io
import json
import re
import sqlite3
from contextlib import contextmanager
from tempfile import TemporaryDirectory
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

import duckdb
import numpy as np
import pandas as pd
import sqlglot

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json", ".sqlite", ".db"}


@dataclass
class TableBundle:
    tables: dict[str, pd.DataFrame]
    source_notes: list[str]


def clean_table_name(name: str) -> str:
    stem = Path(name).stem if "." in name else name
    stem = re.sub(r"[^a-zA-Z0-9_]+", "_", stem).strip("_").lower()
    if not stem:
        stem = "table"
    if stem[0].isdigit():
        stem = f"t_{stem}"
    return stem[:60]


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    cols = []
    seen: dict[str, int] = {}
    for col in out.columns:
        c = str(col).strip()
        c = re.sub(r"[^a-zA-Z0-9_]+", "_", c).strip("_").lower() or "column"
        if c[0].isdigit():
            c = f"c_{c}"
        count = seen.get(c, 0)
        seen[c] = count + 1
        if count:
            c = f"{c}_{count+1}"
        cols.append(c)
    out.columns = cols
    return out


def read_upload(file: Any) -> TableBundle:
    name = getattr(file, "name", "uploaded_file")
    suffix = Path(name).suffix.lower()
    data = file.read()
    return read_bytes(name, suffix, data)


def read_path(path: Path) -> TableBundle:
    suffix = path.suffix.lower()
    return read_bytes(path.name, suffix, path.read_bytes())


def read_bytes(name: str, suffix: str, data: bytes) -> TableBundle:
    tables: dict[str, pd.DataFrame] = {}
    notes: list[str] = []
    base_name = clean_table_name(name)
    if suffix == ".csv":
        df = pd.read_csv(io.BytesIO(data))
        tables[base_name] = normalize_columns(df)
        notes.append(f"Loaded CSV as table `{base_name}` with {len(df)} rows.")
    elif suffix in {".xlsx", ".xls"}:
        sheets = pd.read_excel(io.BytesIO(data), sheet_name=None)
        for sheet, df in sheets.items():
            tname = clean_table_name(f"{base_name}_{sheet}")
            tables[tname] = normalize_columns(df)
            notes.append(f"Loaded sheet `{sheet}` as table `{tname}` with {len(df)} rows.")
    elif suffix == ".json":
        obj = json.loads(data.decode("utf-8", errors="replace"))
        if isinstance(obj, list):
            df = pd.json_normalize(obj)
        elif isinstance(obj, dict):
            # If dict has list values, create separate tables. Otherwise one normalized table.
            list_items = {k: v for k, v in obj.items() if isinstance(v, list)}
            if list_items:
                for key, value in list_items.items():
                    tname = clean_table_name(f"{base_name}_{key}")
                    tables[tname] = normalize_columns(pd.json_normalize(value))
                    notes.append(f"Loaded JSON array `{key}` as table `{tname}`.")
                return TableBundle(tables, notes)
            df = pd.json_normalize(obj)
        else:
            df = pd.DataFrame({"value": [obj]})
        tables[base_name] = normalize_columns(df)
        notes.append(f"Loaded JSON as table `{base_name}` with {len(df)} rows.")
    elif suffix in {".sqlite", ".db"}:
        temp = Path("outputs") / f"temp_{base_name}{suffix}"
        temp.parent.mkdir(exist_ok=True)
        temp.write_bytes(data)
        conn = sqlite3.connect(temp)
        names = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)["name"].tolist()
        for table_name in names:
            df = pd.read_sql_query(f'SELECT * FROM "{table_name}"', conn)
            tname = clean_table_name(table_name)
            tables[tname] = normalize_columns(df)
            notes.append(f"Loaded SQLite table `{table_name}` as `{tname}` with {len(df)} rows.")
        conn.close()
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
    return TableBundle(tables, notes)


def combine_bundles(bundles: list[TableBundle]) -> TableBundle:
    merged: dict[str, pd.DataFrame] = {}
    notes: list[str] = []
    for bundle in bundles:
        for name, df in bundle.tables.items():
            final = name
            i = 2
            while final in merged:
                final = f"{name}_{i}"
                i += 1
            merged[final] = df
        notes.extend(bundle.source_notes)
    return TableBundle(merged, notes)


def infer_column_role(series: pd.Series) -> str:
    name = str(series.name).lower()
    non_null = series.dropna()
    if not len(non_null):
        return "empty"
    if any(token in name for token in ["date", "time", "created", "month", "day"]):
        parsed = pd.to_datetime(non_null, errors="coerce")
        if parsed.notna().mean() > 0.65:
            return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        if series.nunique(dropna=True) <= min(20, max(2, len(series) * 0.05)):
            return "numeric_category"
        return "numeric"
    parsed = pd.to_datetime(non_null, errors="coerce")
    if parsed.notna().mean() > 0.8:
        return "datetime"
    if series.nunique(dropna=True) <= min(50, max(5, len(series) * 0.25)):
        return "category"
    return "text"


def profile_table(df: pd.DataFrame) -> dict[str, Any]:
    rows, cols = df.shape
    missing_cells = int(df.isna().sum().sum())
    total_cells = int(max(rows * cols, 1))
    duplicate_rows = int(df.duplicated().sum())
    profiles = []
    for col in df.columns:
        s = df[col]
        role = infer_column_role(s)
        item = {
            "column": col,
            "role": role,
            "dtype": str(s.dtype),
            "missing": int(s.isna().sum()),
            "missing_pct": round(float(s.isna().mean() * 100), 2),
            "unique": int(s.nunique(dropna=True)),
        }
        if role in {"numeric", "numeric_category"}:
            vals = pd.to_numeric(s, errors="coerce")
            item.update({
                "min": round(float(vals.min()), 4) if vals.notna().any() else None,
                "max": round(float(vals.max()), 4) if vals.notna().any() else None,
                "mean": round(float(vals.mean()), 4) if vals.notna().any() else None,
                "median": round(float(vals.median()), 4) if vals.notna().any() else None,
            })
        profiles.append(item)
    missing_score = max(0.0, 1 - missing_cells / total_cells)
    duplicate_score = max(0.0, 1 - duplicate_rows / max(rows, 1))
    quality_score = round(100 * (0.70 * missing_score + 0.30 * duplicate_score), 1)
    return {
        "rows": rows,
        "columns": cols,
        "missing_cells": missing_cells,
        "duplicate_rows": duplicate_rows,
        "quality_score": quality_score,
        "columns_profile": profiles,
    }


def profile_tables(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    table_profiles = {name: profile_table(df) for name, df in tables.items()}
    total_rows = sum(p["rows"] for p in table_profiles.values())
    avg_quality = round(float(np.mean([p["quality_score"] for p in table_profiles.values()])), 1) if table_profiles else 0.0
    return {"table_profiles": table_profiles, "total_tables": len(tables), "total_rows": total_rows, "avg_quality_score": avg_quality}


@contextmanager
def open_query_database(tables: dict[str, pd.DataFrame]) -> Iterator[duckdb.DuckDBPyConnection]:
    config = {
        "enable_external_access": "false",
        "autoinstall_known_extensions": "false",
        "autoload_known_extensions": "false",
        "memory_limit": "256MB",
        "threads": "2",
        "max_temp_directory_size": "0B",
    }
    with TemporaryDirectory(prefix="datapilot-query-") as directory:
        database = str(Path(directory) / "workspace.duckdb")
        with duckdb.connect(database=database, config=config) as writer:
            for name, frame in tables.items():
                identifier = '"' + name.replace('"', '""') + '"'
                writer.register("_datapilot_source", frame)
                writer.execute(f"CREATE TABLE {identifier} AS SELECT * FROM _datapilot_source")
                writer.unregister("_datapilot_source")
        with duckdb.connect(database=database, read_only=True, config=config) as reader:
            yield reader


def schema_text(tables: dict[str, pd.DataFrame]) -> str:
    lines = []
    for name, df in tables.items():
        cols = ", ".join([f"{c} ({df[c].dtype})" for c in df.columns])
        lines.append(f"Table {name}: {len(df)} rows; columns: {cols}")
    return "\n".join(lines)


def validate_select_sql(sql: str) -> tuple[bool, str]:
    sql_clean = sql.strip().rstrip(";")
    if not sql_clean:
        return False, "SQL is empty."
    forbidden = re.compile(r"\b(insert|update|delete|drop|alter|create|truncate|replace|merge|copy|attach|detach|grant|revoke|call|pragma)\b", re.I)
    if forbidden.search(sql_clean):
        return False, "Only read-only SELECT/WITH queries are allowed."
    try:
        statements = sqlglot.parse(sql_clean, read="duckdb")
        if len(statements) != 1 or statements[0] is None or statements[0].key not in {"select", "union"}:
            return False, "Only SELECT/WITH queries are allowed."
    except Exception as exc:
        return False, f"SQL parse failed: {exc}"
    return True, sql_clean


def execute_sql(tables: dict[str, pd.DataFrame], sql: str, limit: int = 5000) -> tuple[pd.DataFrame | None, str]:
    ok, msg = validate_select_sql(sql)
    if not ok:
        return None, msg
    try:
        row_limit = max(0, min(int(limit), 5000))
        query = f"SELECT * FROM ({msg}) AS q LIMIT {row_limit}"
        with open_query_database(tables) as connection:
            out = connection.execute(query).fetch_df()
        return out, "Query executed successfully."
    except Exception as exc:
        return None, f"Query execution failed: {exc}"


def sample_rows(tables: dict[str, pd.DataFrame], rows: int = 4) -> dict[str, list[dict[str, Any]]]:
    return {name: df.head(rows).replace({np.nan: None}).to_dict(orient="records") for name, df in tables.items()}
