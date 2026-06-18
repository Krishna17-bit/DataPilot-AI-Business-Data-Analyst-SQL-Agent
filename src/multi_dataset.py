from __future__ import annotations

from typing import Any
import pandas as pd


def suggest_relationships(tables: dict[str, pd.DataFrame]) -> list[dict[str, Any]]:
    suggestions = []
    table_names = list(tables.keys())

    # Search for matching column names across tables
    for i, t1 in enumerate(table_names):
        df1 = tables[t1]
        for t2 in table_names[i + 1:]:
            df2 = tables[t2]
            common_cols = set(df1.columns).intersection(set(df2.columns))

            for col in common_cols:
                # Assess matching keys and warn about cardinality
                uniq1 = df1[col].nunique()
                uniq2 = df2[col].nunique()
                total1 = len(df1)
                total2 = len(df2)

                has_dupes1 = uniq1 < total1
                has_dupes2 = uniq2 < total2

                rel_type = "Many-to-Many"
                warning = None
                severity = "Low"

                if not has_dupes1 and not has_dupes2:
                    rel_type = "One-to-One"
                elif not has_dupes1 and has_dupes2:
                    rel_type = "One-to-Many"  # t1 is the One side, t2 is the Many side
                elif has_dupes1 and not has_dupes2:
                    rel_type = "Many-to-One"  # t1 is the Many side, t2 is the One side
                else:
                    rel_type = "Many-to-Many"
                    warning = "Cartesian Product Warning: Duplicate keys exist in both tables. Merging on this column may cause row count explosion."
                    severity = "High"

                suggestions.append({
                    "table_a": t1,
                    "table_b": t2,
                    "column": col,
                    "relationship_type": rel_type,
                    "warning": warning,
                    "severity": severity,
                    "summary": f"Suggest joining `{t1}` and `{t2}` on `{col}` ({rel_type} relationship)."
                })

    return suggestions


def preview_join(df1: pd.DataFrame, df2: pd.DataFrame, col: str, join_type: str = "inner") -> pd.DataFrame:
    # Safely merge dataframes
    if col not in df1.columns or col not in df2.columns:
        raise ValueError(f"Column '{col}' must be present in both tables to merge.")

    # Cast to string or matching type to avoid float/int comparison mismatch issues
    df1_c = df1.copy()
    df2_c = df2.copy()

    # Align types if mismatched
    if df1_c[col].dtype != df2_c[col].dtype:
        df1_c[col] = df1_c[col].astype(str).str.strip()
        df2_c[col] = df2_c[col].astype(str).str.strip()

    merged = pd.merge(df1_c, df2_c, on=col, how=join_type, suffixes=("_left", "_right"))
    return merged
