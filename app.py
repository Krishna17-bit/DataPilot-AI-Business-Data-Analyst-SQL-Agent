from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import (
    categorical_columns,
    cluster_segments,
    correlation_pairs,
    detect_outliers,
    forecast_series,
    kpi_summary,
    numeric_columns,
    segment_analysis,
    time_series_frame,
)
from src.data_engine import (
    TableBundle,
    combine_bundles,
    execute_sql,
    profile_tables,
    read_path,
    read_upload,
    sample_rows,
    schema_text,
    validate_select_sql,
)
from src.llm_client import get_ai_client
from src.table_render import render_dark_table
from src.ui_styles import APP_CSS

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="◼",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(APP_CSS, unsafe_allow_html=True)


def metric_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class='metric-card'>
            <div class='metric-label'>{label}</div>
            <div class='metric-value'>{value}</div>
            <div class='metric-note'>{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_pill(text: str, kind: str = "") -> str:
    cls = ""
    if kind == "danger":
        cls = "pill-danger"
    elif kind == "warn":
        cls = "pill-warn"
    elif kind == "ok":
        cls = "pill-ok"
    return f"<span class='status-pill {cls}'>{text}</span>"


def dark_plot(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="#070707",
        plot_bgcolor="#111111",
        font_color="#ffffff",
        margin=dict(l=12, r=12, t=42, b=12),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="#242424", zerolinecolor="#333333")
    fig.update_yaxes(gridcolor="#242424", zerolinecolor="#333333")
    return fig


def dataframe_summary_text(tables: dict[str, pd.DataFrame], profiles: dict) -> str:
    compact = {
        "tables": {name: {"shape": list(df.shape), "columns": list(df.columns)[:30]} for name, df in tables.items()},
        "profiles": profiles,
        "samples": sample_rows(tables, 4),
    }
    return json.dumps(compact, indent=2, default=str)[:18000]


def default_sql_for_table(table_name: str, df: pd.DataFrame) -> str:
    nums = numeric_columns(df)
    cats = categorical_columns(df)
    if nums and cats:
        return f"SELECT {cats[0]}, COUNT(*) AS rows, SUM({nums[0]}) AS total_{nums[0]}, AVG({nums[0]}) AS avg_{nums[0]} FROM {table_name} GROUP BY {cats[0]} ORDER BY total_{nums[0]} DESC;"
    return f"SELECT * FROM {table_name} LIMIT 25;"


def make_exec_report(tables: dict[str, pd.DataFrame], profiles: dict, selected_table: str, client) -> str:
    df = tables[selected_table]
    kpis = kpi_summary(df)
    outliers = detect_outliers(df)
    corr = correlation_pairs(df)
    seg = segment_analysis(df)
    fallback = f"""
### Executive summary

The dataset contains **{profiles['total_tables']} table(s)** and **{profiles['total_rows']} total rows**. The selected table `{selected_table}` has **{len(df)} rows** and **{len(df.columns)} columns**.

### Data health

Average quality score: **{profiles['avg_quality_score']}%**. The selected table has **{int(df.isna().sum().sum())} missing cells** and **{int(df.duplicated().sum())} duplicate rows**.

### Key signals

- Numeric columns detected: {', '.join(numeric_columns(df)[:8]) or 'None'}
- Segment columns detected: {', '.join(categorical_columns(df)[:8]) or 'None'}
- Outlier rows detected by local scan: {len(outliers)}
- Strong/moderate correlations detected: {len(corr)}

### Recommended next actions

1. Review missing values and duplicate rows before business reporting.
2. Validate outliers with the business owner because they may represent true spikes, refunds, one-off enterprise deals, or data-entry errors.
3. Use the SQL Lab to confirm KPI definitions before exporting client-facing reports.
4. Use the segment tab to identify which customer/product/channel groups drive the main metric.
""".strip()
    prompt = f"""
You are a senior business data analyst. Write a concise executive report for a client.
Do not invent facts. Use only the profile and samples below. Mention risks and recommended next actions.

SELECTED TABLE: {selected_table}
LOCAL KPI SUMMARY:
{json.dumps(kpis, indent=2, default=str)}

DATA CONTEXT:
{dataframe_summary_text(tables, profiles)}

OUTLIER COUNT: {len(outliers)}
CORRELATION PAIRS:
{corr.head(12).to_json(orient='records') if not corr.empty else '[]'}
SEGMENT PREVIEW:
{seg.head(8).to_json(orient='records') if not seg.empty else '[]'}
"""
    return client.generate(prompt, fallback=fallback)


client = get_ai_client()

with st.sidebar:
    st.markdown("### DataPilot AI")
    st.markdown(
        "<span class='small-muted'>Business data analyst and SQL workspace for messy Excel/CSV/JSON/SQLite files, KPI dashboards, SQL analysis, anomaly detection, forecasting, segmentation, and executive exports.</span>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown("**Connection status**")
    if client.configured:
        st.success("AI reasoning engine configured")
    else:
        st.warning("Local analytics mode")
    st.caption(client.status_help)
    st.divider()
    st.markdown("**Built-in analytics**")
    st.markdown(
        "- CSV / Excel / JSON / SQLite loading\n"
        "- DuckDB SQL execution\n"
        "- Data quality scoring\n"
        "- KPI dashboard\n"
        "- Missing / duplicate review\n"
        "- Outlier detection\n"
        "- Correlation scan\n"
        "- Forecasting\n"
        "- Segment analysis\n"
        "- SQL audit log\n"
        "- Client-ready exports"
    )
    st.divider()
    max_preview_rows = st.slider("Preview rows", 50, 1000, 250, 50)

st.markdown(
    """
    <div class='hero'>
        <div class='hero-title'>DataPilot AI</div>
        <div class='hero-subtitle'>
            AI business data analyst and SQL agent for teams that need fast insight from messy spreadsheets,
            CSV exports, JSON records, and SQLite databases. Built for profiling, KPI analysis, safe SQL,
            anomaly detection, forecasting, customer/product segmentation, and audit-ready reports.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("## 1. Upload data or use sample business dataset")
up_col, opt_col = st.columns([1.35, 1])
with up_col:
    uploads = st.file_uploader(
        "Upload CSV, Excel, JSON, or SQLite database",
        type=["csv", "xlsx", "xls", "json", "sqlite", "db"],
        accept_multiple_files=True,
    )
with opt_col:
    use_sample = st.checkbox("Use included sample business dataset", value=True)
    st.markdown(
        "<span class='small-muted'>First test: keep sample checked and click Run analysis. The sample includes sales, customers, and inventory tables.</span>",
        unsafe_allow_html=True,
    )

run_col, _ = st.columns([1, 1.2])
with run_col:
    run = st.button("Run data analysis", use_container_width=True)

if "tables" not in st.session_state:
    st.session_state.tables = {}
if "profiles" not in st.session_state:
    st.session_state.profiles = {}
if "source_notes" not in st.session_state:
    st.session_state.source_notes = []
if "sql_audit" not in st.session_state:
    st.session_state.sql_audit = []
if "exec_report" not in st.session_state:
    st.session_state.exec_report = ""

if run:
    bundles: list[TableBundle] = []
    with st.spinner("Loading files, normalizing schemas, profiling data, and preparing SQL workspace..."):
        if uploads:
            for upload in uploads:
                bundles.append(read_upload(upload))
        if use_sample and not uploads:
            bundles.append(read_path(SAMPLE_DIR / "sales_transactions.csv"))
            bundles.append(read_path(SAMPLE_DIR / "customer_accounts.csv"))
            bundles.append(read_path(SAMPLE_DIR / "inventory_snapshot.csv"))
        if not bundles:
            st.error("Upload at least one file or keep the sample dataset enabled.")
        else:
            bundle = combine_bundles(bundles)
            st.session_state.tables = bundle.tables
            st.session_state.source_notes = bundle.source_notes
            st.session_state.profiles = profile_tables(bundle.tables)
            st.session_state.exec_report = ""
            st.success("Data workspace ready.")

tables: dict[str, pd.DataFrame] = st.session_state.tables
profiles = st.session_state.profiles
source_notes = st.session_state.source_notes

if not tables:
    st.divider()
    with st.expander("How to test quickly", expanded=True):
        st.markdown(
            """
            1. Keep **Use included sample business dataset** checked.
            2. Click **Run data analysis**.
            3. Open **Data Health** for missing values, duplicates, schema, and quality score.
            4. Open **KPI Dashboard** for charts and metric summaries.
            5. Open **SQL Lab** and run the default DuckDB query.
            6. Open **Anomaly Detection** to see unusual revenue/profit values.
            7. Open **Forecasting** to forecast the selected metric.
            8. Open **Executive Report** to generate a client-ready report.
            """
        )
    st.stop()

st.divider()
st.markdown("## Workflow result")
mc1, mc2, mc3, mc4 = st.columns(4)
with mc1:
    metric_card("Tables loaded", str(profiles.get("total_tables", 0)), "CSV / Excel / JSON / SQLite")
with mc2:
    metric_card("Total rows", f"{profiles.get('total_rows', 0):,}", "Across all tables")
with mc3:
    metric_card("Avg quality", f"{profiles.get('avg_quality_score', 0)}%", "Missing + duplicate score")
with mc4:
    all_cols = sum(len(df.columns) for df in tables.values())
    metric_card("Columns", str(all_cols), "Normalized SQL-safe names")

st.markdown(" ".join([status_pill(note[:70] + ("..." if len(note) > 70 else ""), "ok") for note in source_notes[:6]]), unsafe_allow_html=True)

selected_table = st.selectbox("Active table", list(tables.keys()))
df = tables[selected_table]
profile = profiles["table_profiles"][selected_table]

tabs = st.tabs([
    "Data Health",
    "KPI Dashboard",
    "Ask Data",
    "SQL Lab",
    "Anomaly Detection",
    "Forecasting",
    "Segment Analysis",
    "Executive Report",
    "Export Center",
])

with tabs[0]:
    st.markdown("### Data health and schema")
    h1, h2, h3, h4 = st.columns(4)
    with h1:
        metric_card("Rows", f"{profile['rows']:,}", selected_table)
    with h2:
        metric_card("Missing cells", f"{profile['missing_cells']:,}", "Needs cleaning if high")
    with h3:
        metric_card("Duplicate rows", f"{profile['duplicate_rows']:,}", "Exact duplicate scan")
    with h4:
        metric_card("Quality score", f"{profile['quality_score']}%", "Higher is cleaner")

    st.markdown("#### Column profile")
    render_dark_table(pd.DataFrame(profile["columns_profile"]), height=420, max_rows=max_preview_rows)

    st.markdown("#### Preview")
    render_dark_table(df.head(max_preview_rows), height=420, max_rows=max_preview_rows)

    st.markdown("#### Data quality notes")
    notes = []
    if profile["missing_cells"]:
        notes.append(status_pill(f"{profile['missing_cells']} missing cells", "warn"))
    else:
        notes.append(status_pill("No missing cells detected", "ok"))
    if profile["duplicate_rows"]:
        notes.append(status_pill(f"{profile['duplicate_rows']} duplicate rows", "warn"))
    else:
        notes.append(status_pill("No duplicate rows detected", "ok"))
    st.markdown(" ".join(notes), unsafe_allow_html=True)

with tabs[1]:
    st.markdown("### KPI dashboard")
    kpis = kpi_summary(df)
    st.markdown(f"<div class='panel'><b>Auto KPI summary</b><br><pre>{json.dumps(kpis, indent=2, default=str)}</pre></div>", unsafe_allow_html=True)
    nums = numeric_columns(df)
    cats = categorical_columns(df)
    dates = [c for c in df.columns if c in df.columns and str(c).lower()]

    c1, c2 = st.columns([1, 1])
    with c1:
        if nums and cats:
            group_col = st.selectbox("Group by", cats, key="kpi_group")
            metric_col = st.selectbox("Metric", nums, key="kpi_metric")
            grouped = df.groupby(group_col, dropna=False)[metric_col].sum().reset_index().sort_values(metric_col, ascending=False).head(20)
            fig = px.bar(grouped, x=group_col, y=metric_col, title=f"{metric_col} by {group_col}")
            st.plotly_chart(dark_plot(fig), use_container_width=True)
        else:
            st.info("Need at least one numeric and one categorical column for grouped KPI chart.")
    with c2:
        ts, date_col, metric_col = time_series_frame(df)
        if ts is not None:
            fig = px.line(ts, x=date_col, y=metric_col, title=f"{metric_col} over time")
            st.plotly_chart(dark_plot(fig), use_container_width=True)
        elif len(nums) >= 1:
            metric_col = nums[0]
            fig = px.histogram(df, x=metric_col, title=f"Distribution of {metric_col}")
            st.plotly_chart(dark_plot(fig), use_container_width=True)
        else:
            st.info("No numeric metric available for charts.")

    st.markdown("#### Correlation scan")
    corr = correlation_pairs(df)
    render_dark_table(corr, height=260)

with tabs[2]:
    st.markdown("### Ask data")
    question = st.text_input("Question", placeholder="Example: Which segment or product is driving revenue and what should we check next?")
    if st.button("Answer with data context", use_container_width=True):
        fallback = "Local mode: use the Data Health, KPI Dashboard, SQL Lab, and Segment Analysis tabs to answer this question. Add your local API key in .env for narrative analysis."
        prompt = f"""
You are a careful business data analyst. Answer the user's question using only this dataset context.
Be practical. Mention which table/columns support the answer. If the data is insufficient, say what is missing.

Question: {question}

Schema:
{schema_text(tables)}

Profiles and samples:
{dataframe_summary_text(tables, profiles)}
"""
        st.session_state.ask_answer = client.generate(prompt, fallback=fallback)
    answer = st.session_state.get("ask_answer")
    if answer:
        st.markdown(f"<div class='panel'>{answer}</div>", unsafe_allow_html=True)

with tabs[3]:
    st.markdown("### SQL Lab")
    st.caption("DuckDB read-only SQL workspace. Only SELECT/WITH queries are allowed. Uploaded tables are registered with normalized table names.")
    st.markdown("#### Available schema")
    st.code(schema_text(tables), language="text")
    default_sql = default_sql_for_table(selected_table, df)
    sql = st.text_area("SQL query", value=default_sql, height=170)
    ok, msg = validate_select_sql(sql)
    if ok:
        st.markdown(status_pill("SQL validation passed", "ok"), unsafe_allow_html=True)
    else:
        st.markdown(status_pill(msg, "danger"), unsafe_allow_html=True)
    if st.button("Run SQL query", use_container_width=True):
        result, status = execute_sql(tables, sql)
        st.session_state.sql_result = result
        st.session_state.sql_status = status
        st.session_state.sql_audit.append({"timestamp": datetime.utcnow().isoformat(), "sql": sql, "status": status})
    if st.session_state.get("sql_status"):
        if st.session_state.sql_result is not None:
            st.success(st.session_state.sql_status)
            render_dark_table(st.session_state.sql_result, height=420, max_rows=max_preview_rows)
            numeric_result_cols = numeric_columns(st.session_state.sql_result)
            cat_result_cols = categorical_columns(st.session_state.sql_result)
            if numeric_result_cols and cat_result_cols:
                fig = px.bar(st.session_state.sql_result.head(30), x=cat_result_cols[0], y=numeric_result_cols[0], title="SQL result chart")
                st.plotly_chart(dark_plot(fig), use_container_width=True)
        else:
            st.error(st.session_state.sql_status)

with tabs[4]:
    st.markdown("### Anomaly detection")
    outliers = detect_outliers(df)
    if outliers.empty:
        st.success("No numeric outliers detected by IQR scan.")
    else:
        severity_counts = outliers["severity"].value_counts().to_dict()
        st.markdown(" ".join([status_pill(f"{k}: {v}", "danger" if k == "High" else "warn") for k, v in severity_counts.items()]), unsafe_allow_html=True)
        render_dark_table(outliers, height=420, max_rows=max_preview_rows)
        nums = numeric_columns(df)
        if nums:
            anomaly_col = st.selectbox("Visualize numeric column", nums, key="anomaly_col")
            plot_df = df[[anomaly_col]].copy().reset_index().rename(columns={"index": "row_index"})
            plot_df[anomaly_col] = pd.to_numeric(plot_df[anomaly_col], errors="coerce")
            fig = px.scatter(plot_df, x="row_index", y=anomaly_col, title=f"Outlier scan for {anomaly_col}")
            st.plotly_chart(dark_plot(fig), use_container_width=True)

with tabs[5]:
    st.markdown("### Forecasting")
    nums = numeric_columns(df)
    date_candidates = []
    for col in df.columns:
        parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().mean() > 0.65:
            date_candidates.append(col)
    if nums and date_candidates:
        fc1, fc2, fc3 = st.columns([1, 1, 1])
        with fc1:
            date_col = st.selectbox("Date column", date_candidates)
        with fc2:
            metric_col = st.selectbox("Metric column", nums, index=0)
        with fc3:
            periods = st.slider("Forecast days", 7, 120, 30, 7)
        forecast = forecast_series(df, periods=periods, date_col=date_col, metric_col=metric_col)
        if forecast.empty:
            st.warning("Not enough clean time-series rows for forecasting.")
        else:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["actual"], mode="lines", name="Actual"))
            fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["forecast"], mode="lines", name="Forecast"))
            fig.update_layout(title=f"Simple forecast for {metric_col}")
            st.plotly_chart(dark_plot(fig), use_container_width=True)
            render_dark_table(forecast.tail(periods + 10), height=340)
    else:
        st.info("Forecasting needs at least one date-like column and one numeric metric column.")

with tabs[6]:
    st.markdown("### Segment analysis")
    nums = numeric_columns(df)
    cats = categorical_columns(df)
    if nums and cats:
        sg1, sg2 = st.columns(2)
        with sg1:
            seg_col = st.selectbox("Segment column", cats, key="seg_col")
        with sg2:
            seg_metric = st.selectbox("Metric", nums, key="seg_metric")
        seg_df = segment_analysis(df, metric=seg_metric, group_col=seg_col)
        render_dark_table(seg_df, height=360, max_rows=max_preview_rows)
        fig = px.bar(seg_df.head(20), x=seg_col, y=f"total_{seg_metric}", title=f"Total {seg_metric} by {seg_col}")
        st.plotly_chart(dark_plot(fig), use_container_width=True)
    else:
        st.info("Segment analysis needs one categorical column and one numeric column.")
    st.markdown("#### AI-style numeric clustering")
    clusters = cluster_segments(df)
    render_dark_table(clusters, height=300)

with tabs[7]:
    st.markdown("### Executive report")
    st.caption("Generates a client-ready business analysis summary using the local profile. AI narrative is added when configured.")
    if st.button("Generate executive report", use_container_width=True):
        with st.spinner("Preparing executive summary, risks, and next actions..."):
            st.session_state.exec_report = make_exec_report(tables, profiles, selected_table, client)
    report = st.session_state.exec_report
    if report:
        st.markdown(f"<div class='panel'>{report}</div>", unsafe_allow_html=True)
    else:
        st.info("Click Generate executive report.")

with tabs[8]:
    st.markdown("### Export Center")
    audit_payload = {
        "created_at": datetime.utcnow().isoformat(),
        "tables": {name: {"rows": len(df_), "columns": list(df_.columns)} for name, df_ in tables.items()},
        "profiles": profiles,
        "sql_audit": st.session_state.sql_audit,
        "executive_report": st.session_state.exec_report,
    }
    st.download_button("Download audit JSON", data=json.dumps(audit_payload, indent=2, default=str), file_name="datapilot_audit.json", mime="application/json", use_container_width=True)
    st.download_button("Download active table CSV", data=df.to_csv(index=False), file_name=f"{selected_table}.csv", mime="text/csv", use_container_width=True)
    profile_csv = pd.DataFrame(profile["columns_profile"]).to_csv(index=False)
    st.download_button("Download profile CSV", data=profile_csv, file_name=f"{selected_table}_profile.csv", mime="text/csv", use_container_width=True)
    report_text = st.session_state.exec_report or "Generate executive report first."
    st.download_button("Download report MD", data=report_text, file_name="datapilot_executive_report.md", mime="text/markdown", use_container_width=True)
    st.markdown("#### SQL audit log")
    render_dark_table(pd.DataFrame(st.session_state.sql_audit), height=280)
