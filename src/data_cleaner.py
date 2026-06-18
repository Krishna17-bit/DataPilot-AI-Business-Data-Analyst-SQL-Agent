from __future__ import annotations

import re
from typing import Any
import numpy as np
import pandas as pd


def generate_cleaning_suggestions(df: pd.DataFrame) -> list[dict[str, Any]]:
    suggestions = []

    # 1. Missing values check
    for col in df.columns:
        nulls = int(df[col].isna().sum())
        if nulls > 0:
            null_pct = float(df[col].isna().mean() * 100)
            severity = "High" if null_pct > 30 else "Medium"
            suggestions.append({
                "type": "fill_missing",
                "severity": severity,
                "column": col,
                "summary": f"Column `{col}` has {nulls} missing values ({null_pct:.1f}%).",
                "suggested_fix": f"Impute missing values in `{col}` using the column median or mode.",
                "step_config": {"type": "fill_missing", "column": col, "method": "median" if pd.api.types.is_numeric_dtype(df[col]) else "mode"}
            })

    # 2. Duplicate rows check
    dupes = int(df.duplicated().sum())
    if dupes > 0:
        suggestions.append({
            "type": "remove_duplicates",
            "severity": "Medium",
            "column": "ALL",
            "summary": f"Dataset contains {dupes} exact duplicate rows.",
            "suggested_fix": "Remove the duplicate rows to ensure analytical integrity.",
            "step_config": {"type": "remove_duplicates"}
        })

    # 3. Invalid emails check
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            # Sample check for emails
            sample_non_null = df[col].dropna().head(100)
            if sample_non_null.empty:
                continue
            email_like = sample_non_null.astype(str).str.contains(r"@").mean()
            if email_like > 0.4:
                # Run complete email format check
                email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
                valid_mask = df[col].dropna().astype(str).str.match(email_pattern)
                invalid_cnt = int((~valid_mask).sum())
                if invalid_cnt > 0:
                    suggestions.append({
                        "type": "fix_invalid_emails",
                        "severity": "High",
                        "column": col,
                        "summary": f"Column `{col}` appears to contain {invalid_cnt} invalid email patterns.",
                        "suggested_fix": "Trim whitespaces and lowercase string, or flag invalid formats.",
                        "step_config": {"type": "normalize_categories", "column": col}
                    })

    # 4. Outliers check
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            clean = df[col].dropna()
            if len(clean) >= 8:
                q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
                iqr = q3 - q1
                if iqr > 0:
                    outliers = ((clean < (q1 - 1.5 * iqr)) | (clean > (q3 + 1.5 * iqr))).sum()
                    if outliers > 0:
                        suggestions.append({
                            "type": "remove_outliers",
                            "severity": "Low",
                            "column": col,
                            "summary": f"Column `{col}` contains {outliers} outlier values based on IQR.",
                            "suggested_fix": "Cap values at 1.5x IQR boundaries or flag them.",
                            "step_config": {"type": "filter_rows", "column": col, "op": "iqr_bounds"}
                        })

    # 5. Text whitespace check
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            spaces = df[col].dropna().astype(str).str.strip().ne(df[col].dropna().astype(str)).sum()
            if spaces > 0:
                suggestions.append({
                    "type": "trim_whitespace",
                    "severity": "Low",
                    "column": col,
                    "summary": f"Column `{col}` has {spaces} strings with leading/trailing whitespaces.",
                    "suggested_fix": "Strip leading and trailing spaces.",
                    "step_config": {"type": "trim_whitespace", "column": col}
                })

    return suggestions


def apply_recipe_step(df: pd.DataFrame, step: dict[str, Any]) -> pd.DataFrame:
    out = df.copy()
    step_type = step.get("type")
    col = step.get("column")

    if step_type == "fill_missing":
        method = step.get("method", "median")
        val = step.get("value")
        if val is not None:
            out[col] = out[col].fillna(val)
        elif method == "median" and pd.api.types.is_numeric_dtype(out[col]):
            out[col] = out[col].fillna(out[col].median())
        elif method == "mean" and pd.api.types.is_numeric_dtype(out[col]):
            out[col] = out[col].fillna(out[col].mean())
        elif method == "mode":
            mode_val = out[col].mode()
            if not mode_val.empty:
                out[col] = out[col].fillna(mode_val[0])
            else:
                out[col] = out[col].fillna("Missing")
        else:
            out[col] = out[col].fillna("Missing")

    elif step_type == "remove_duplicates":
        out = out.drop_duplicates().reset_index(drop=True)

    elif step_type == "normalize_categories":
        if col in out.columns:
            out[col] = out[col].astype(str).str.strip().str.lower()

    elif step_type == "trim_whitespace":
        if col in out.columns:
            out[col] = out[col].astype(str).str.strip()

    elif step_type == "parse_dates":
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce")

    elif step_type == "change_type":
        target_type = step.get("target_type", "string")
        if col in out.columns:
            if target_type == "int":
                out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0).astype(int)
            elif target_type == "float":
                out[col] = pd.to_numeric(out[col], errors="coerce")
            elif target_type == "string":
                out[col] = out[col].astype(str)

    elif step_type == "filter_rows":
        op = step.get("op", "==")
        val = step.get("value")
        if op == "iqr_bounds" and pd.api.types.is_numeric_dtype(out[col]):
            q1 = out[col].quantile(0.25)
            q3 = out[col].quantile(0.75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            out = out[(out[col] >= lower) & (out[col] <= upper)]
        elif val is not None:
            if op == "==":
                out = out[out[col].astype(str) == str(val)]
            elif op == "!=":
                out = out[out[col].astype(str) != str(val)]
            elif op == ">":
                out = out[pd.to_numeric(out[col], errors="coerce") > float(val)]
            elif op == "<":
                out = out[pd.to_numeric(out[col], errors="coerce") < float(val)]
            elif op == ">=":
                out = out[pd.to_numeric(out[col], errors="coerce") >= float(val)]
            elif op == "<=":
                out = out[pd.to_numeric(out[col], errors="coerce") <= float(val)]

    elif step_type == "rename_column":
        to_col = step.get("to")
        if col in out.columns and to_col:
            out = out.rename(columns={col: to_col})

    elif step_type == "drop_column":
        if col in out.columns:
            out = out.drop(columns=[col])

    elif step_type == "create_calculated_column":
        new_col = step.get("new_column")
        expr = step.get("expression", "")  # e.g., "col1 * col2"
        if new_col and expr:
            try:
                # Safe evaluate simple operations
                tokens = re.split(r"([\+\-\*\/])", expr)
                if len(tokens) == 3:
                    c1, op, c2 = tokens[0].strip(), tokens[1].strip(), tokens[2].strip()
                    s1 = pd.to_numeric(out[c1], errors="coerce") if c1 in out.columns else float(c1)
                    s2 = pd.to_numeric(out[c2], errors="coerce") if c2 in out.columns else float(c2)
                    if op == "+":
                        out[new_col] = s1 + s2
                    elif op == "-":
                        out[new_col] = s1 - s2
                    elif op == "*":
                        out[new_col] = s1 * s2
                    elif op == "/":
                        out[new_col] = s1 / s2
            except Exception:
                pass

    return out


def apply_recipe(df: pd.DataFrame, steps: list[dict[str, Any]]) -> pd.DataFrame:
    out = df.copy()
    for step in sorted(steps, key=lambda s: s.get("step", 0)):
        out = apply_recipe_step(out, step)
    return out
