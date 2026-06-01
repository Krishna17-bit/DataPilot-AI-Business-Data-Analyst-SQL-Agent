from __future__ import annotations

import json
import pandas as pd
import streamlit as st


def render_dark_table(df: pd.DataFrame, height: int = 340, max_rows: int = 250) -> None:
    if df is None or df.empty:
        st.info("No rows to display.")
        return
    safe = df.head(max_rows).copy()
    for col in safe.columns:
        safe[col] = safe[col].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, (dict, list)) else x)
    html = safe.to_html(index=False, escape=True)
    suffix = "" if len(df) <= max_rows else f"<div class='small-muted' style='padding:10px 14px;'>Showing {max_rows} of {len(df)} rows.</div>"
    st.markdown(f"<div class='dark-table-scroll' style='max-height:{height}px;'>{html}{suffix}</div>", unsafe_allow_html=True)
