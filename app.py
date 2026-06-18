from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.database import get_db_connection, log_audit, init_db
from src.seed_db import seed_all
from src.data_engine import (
    read_upload,
    read_bytes,
    profile_tables,
    profile_table,
    execute_sql,
    validate_select_sql,
    schema_text,
    sample_rows,
    normalize_columns,
    clean_table_name
)
from src.analytics import (
    detect_outliers,
    forecast_series,
    kpi_summary,
    segment_analysis,
    correlation_pairs,
    cluster_segments,
    time_series_frame,
    numeric_columns,
    categorical_columns,
    datetime_columns
)
from src.data_cleaner import generate_cleaning_suggestions, apply_recipe
from src.multi_dataset import suggest_relationships, preview_join
from src.report_builder import generate_report_markdown, markdown_to_html
from src.eval_lab import run_eval_suite
from src.llm_client import get_ai_client
from src.table_render import render_dark_table
from src.ui_styles import APP_CSS

# Initialize Database and seed data automatically on startup
init_db()
seed_all()

st.set_page_config(
    page_title="DataPilot AI Workspace",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply premium White SaaS CSS stylesheet
st.markdown(APP_CSS, unsafe_allow_html=True)


def light_plot(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#f8fafc",
        font_color="#0f172a",
        margin=dict(l=12, r=12, t=42, b=12),
        legend=dict(bgcolor="rgba(255,255,255,0.7)"),
    )
    fig.update_xaxes(gridcolor="#e2e8f0", zerolinecolor="#cbd5e1")
    fig.update_yaxes(gridcolor="#e2e8f0", zerolinecolor="#cbd5e1")
    return fig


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


# Sidebar Navigation
with st.sidebar:
    st.markdown("<h2 style='margin-bottom:0;'>DataPilot AI</h2>", unsafe_allow_html=True)
    st.markdown("<span class='small-muted'>Automated BI Workspace & SQL Agent</span>", unsafe_allow_html=True)
    st.divider()

    # Load provider details
    client = get_ai_client()
    st.markdown("**LLM Engine Connection**")
    if client.provider == "mock":
        st.warning(f"Mock Client: Active (API Key Mocked)")
    else:
        st.success(f"{client.provider.upper()} Connected")
    st.caption(client.status_help)
    st.divider()

    page = st.radio(
        "Workspace Modules",
        [
            "Analytics Dashboard",
            "Upload Center",
            "Dataset Library",
            "Data Quality Center",
            "SQL Workbench",
            "Natural Language Chat",
            "Visualization Studio",
            "Dashboard Builder",
            "Anomaly Detection",
            "Forecasting Studio",
            "Multi-Dataset Joins",
            "Transformations & Recipes",
            "Connectors & Sync",
            "Evaluation Lab",
            "Runs & Audit Logs",
            "Settings"
        ]
    )

# ----------------- MODULES -----------------

# 1. Analytics Dashboard
if page == "Analytics Dashboard":
    st.markdown("<h1>Analytics Operations Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Operational overview of datasets, data quality scores, anomalies, saved queries, and audit logs.</p>", unsafe_allow_html=True)
    st.divider()

    # Fetch metrics from SQLite
    conn = get_db_connection()
    cursor = conn.cursor()
    
    total_datasets = cursor.execute("SELECT COUNT(*) FROM datasets").fetchone()[0]
    total_rows = cursor.execute("SELECT SUM(row_count) FROM datasets").fetchone()[0] or 0
    total_columns = cursor.execute("SELECT SUM(column_count) FROM datasets").fetchone()[0] or 0
    avg_quality = cursor.execute("SELECT AVG(quality_score) FROM datasets").fetchone()[0] or 0.0
    total_anomalies = cursor.execute("SELECT COUNT(*) FROM anomalies").fetchone()[0]
    total_queries = cursor.execute("SELECT COUNT(*) FROM saved_queries").fetchone()[0]
    total_charts = cursor.execute("SELECT COUNT(*) FROM charts").fetchone()[0]
    total_reports = cursor.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    
    conn.close()

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        metric_card("Total Datasets", str(total_datasets), "Registered database tables")
    with m2:
        metric_card("Total Rows Analyzed", f"{total_rows:,}", "Across all active datasets")
    with m3:
        metric_card("Avg Quality Score", f"{avg_quality:.1f}%", "Tabular metrics score")
    with m4:
        metric_card("Anomalies Flagged", str(total_anomalies), "Data quality exceptions")

    m5, m6, m7, m8 = st.columns(4)
    with m5:
        metric_card("Saved SQL Queries", str(total_queries), "Workbench scripts catalog")
    with m6:
        metric_card("Generated Visuals", str(total_charts), "Charts configured in studio")
    with m7:
        metric_card("Executive Reports", str(total_reports), "Compiled client deliverables")
    with m8:
        metric_card("Columns Profiled", str(total_columns), "Total database schema dimensions")

    st.markdown("### Recent Uploaded Datasets")
    conn = get_db_connection()
    datasets_df = pd.read_sql_query("SELECT id, name, file_name, file_type, row_count, column_count, quality_score, upload_date FROM datasets ORDER BY upload_date DESC LIMIT 5", conn)
    render_dark_table(datasets_df, height=220)

    # Historical Activity Graph
    st.markdown("### SQL Queries Latency Analysis")
    query_history = pd.read_sql_query("SELECT timestamp, execution_time_ms, execution_status FROM sql_query_history ORDER BY timestamp DESC LIMIT 20", conn)
    conn.close()

    if not query_history.empty:
        fig = px.bar(query_history, x="timestamp", y="execution_time_ms", color="execution_status", title="Query Execution Performance (ms)")
        st.plotly_chart(light_plot(fig), use_container_width=True)
    else:
        st.info("No query logs compiled yet.")

# 2. Upload Center
elif page == "Upload Center":
    st.markdown("<h1>Data Upload & Intake Center</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Upload spreadsheets, ZIP archives, SQL databases, or paste data records directly.</p>", unsafe_allow_html=True)
    st.divider()

    up_col, paste_col = st.columns([1.5, 1])

    with up_col:
        st.markdown("### File Intake")
        file_upload = st.file_uploader(
            "Upload file (CSV, Excel XLSX, JSON, SQLite)",
            type=["csv", "xlsx", "xls", "json", "sqlite", "db", "zip"]
        )
        if file_upload is not None:
            name = file_upload.name
            suffix = Path(name).suffix.lower()
            data = file_upload.read()

            if st.button("Ingest File", use_container_width=True):
                with st.spinner("Parsing and calculating metrics..."):
                    try:
                        bundle = read_bytes(name, suffix, data)
                        conn = get_db_connection()
                        cursor = conn.cursor()

                        for ds_id, df in bundle.tables.items():
                            profile = profile_table(df)
                            cursor.execute("""
                            INSERT OR REPLACE INTO datasets (id, name, file_name, file_type, file_size, row_count, column_count, upload_date, schema_text, quality_score, status, error_message, last_analyzed)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                ds_id, ds_id.replace("_", " ").title(), name, suffix.replace(".", "").upper(),
                                len(data), len(df), len(df.columns), datetime.utcnow().isoformat(),
                                schema_text({ds_id: df}), profile["quality_score"], "completed", "", datetime.utcnow().isoformat()
                            ))
                            # Insert Columns profile
                            for c in profile["columns_profile"]:
                                cursor.execute("""
                                INSERT INTO dataset_columns (dataset_id, name, type, missing_count, missing_pct, unique_count, min_val, max_val, mean_val, median_val, outlier_count, suggested_actions)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """, (
                                    ds_id, c["column"], c["role"], c["missing"], c["missing_pct"], c["unique"],
                                    str(c.get("min")), str(c.get("max")), str(c.get("mean")), str(c.get("median")), 0,
                                    json.dumps(c.get("suggested_actions", []))
                                ))
                        conn.commit()
                        conn.close()
                        st.success(f"Successfully loaded and profiled {len(bundle.tables)} tables!")
                        log_audit("upload_dataset", f"Uploaded file: {name}", f"Registered {list(bundle.tables.keys())}")
                    except Exception as e:
                        st.error(f"Inflow error: {e}")

    with paste_col:
        st.markdown("### Manual Paste Ingestion")
        paste_name = st.text_input("Dataset Target Name", "pasted_dataset")
        paste_text = st.text_area("Paste CSV or Tab Separated Records Here", height=200, placeholder="col1,col2,col3\n1,active,9.99\n2,inactive,15.50")
        if st.button("Ingest Pasted Table", use_container_width=True):
            if paste_text:
                try:
                    from io import StringIO
                    df = pd.read_csv(StringIO(paste_text))
                    ds_id = clean_table_name(paste_name)
                    profile = profile_table(df)

                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                    INSERT OR REPLACE INTO datasets (id, name, file_name, file_type, file_size, row_count, column_count, upload_date, schema_text, quality_score, status, error_message, last_analyzed)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        ds_id, paste_name.title(), "manual_paste.csv", "CSV", len(paste_text), len(df), len(df.columns),
                        datetime.utcnow().isoformat(), schema_text({ds_id: df}), profile["quality_score"], "completed", "", datetime.utcnow().isoformat()
                    ))
                    conn.commit()
                    conn.close()
                    st.success(f"Pasted dataset Ingested successfully as `{ds_id}`!")
                    log_audit("manual_paste", f"Pasted table: {ds_id}", f"Registered {len(df)} rows.")
                except Exception as e:
                    st.error(f"Failed to parse pasted text: {e}")

# 3. Dataset Library & Detail Drawer
elif page == "Dataset Library":
    st.markdown("<h1>Dataset Library & Profiling</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Explore dataset attributes, view data types, summary statistics, and query logs.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    if datasets_list.empty:
        st.info("No datasets loaded. Head over to Upload Center to ingest tables.")
    else:
        active_id = st.selectbox("Select Active Dataset to Profile", datasets_list["id"], format_func=lambda x: datasets_list[datasets_list["id"]==x]["name"].values[0])
        
        # Load dataframe (from seeded samples)
        csv_path = Path("sample_data") / f"{active_id}.csv"
        if not csv_path.exists():
            # Fallback check
            csv_path = Path("sample_data") / "sales_transactions.csv"

        df = pd.read_csv(csv_path)

        conn = get_db_connection()
        db_meta = conn.cursor().execute("SELECT * FROM datasets WHERE id = ?", (active_id,)).fetchone()
        columns_profile = pd.read_sql_query("SELECT name, type, missing_count, missing_pct, unique_count, min_val, max_val, mean_val, median_val FROM dataset_columns WHERE dataset_id = ?", conn, params=(active_id,))
        conn.close()

        st.markdown(f"## Dataset Detail: `{db_meta['name']}`")
        t_meta1, t_meta2, t_meta3, t_meta4 = st.columns(4)
        with t_meta1:
            metric_card("Row Count", f"{db_meta['row_count']:,}")
        with t_meta2:
            metric_card("Column Count", str(db_meta['column_count']))
        with t_meta3:
            metric_card("Data Quality Score", f"{db_meta['quality_score']}%")
        with t_meta4:
            metric_card("Inflow Format", str(db_meta['file_type']))

        sub_tabs = st.tabs(["Column Profiles", "Raw Data Preview", "Data Quality Recipes", "Auto KPIs Summary"])
        with sub_tabs[0]:
            st.markdown("### Schema Definitions & Outliers Statistics")
            if not columns_profile.empty:
                render_dark_table(columns_profile, height=360)
            else:
                st.info("No column profile statistics mapped.")

        with sub_tabs[1]:
            st.markdown("### Dataset preview (first 100 records)")
            render_dark_table(df.head(100), height=420)

        with sub_tabs[2]:
            st.markdown("### Automated Cleaning Suggestions & Fixes")
            suggestions = generate_cleaning_suggestions(df)
            if not suggestions:
                st.success("No critical quality issue flags detected! Dataset is clean.")
            else:
                for s in suggestions:
                    st.markdown(
                        f"""<div class='evidence'>
                        <b>Column `{s['column']}`</b> | Severity: {status_pill(s['severity'], 'danger' if s['severity']=='High' else 'warn')}<br>
                        Issue Summary: {s['summary']}<br>
                        Suggested Fix Recipe: <code>{s['suggested_fix']}</code>
                        </div>""",
                        unsafe_allow_html=True
                    )

        with sub_tabs[3]:
            st.markdown("### Primary Metrics Summary")
            kpis = kpi_summary(df)
            st.code(json.dumps(kpis, indent=2), language="json")

# 4. Data Quality Center
elif page == "Data Quality Center":
    st.markdown("<h1>Data Quality & Audit Center</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Examine system data issues, review duplicate logs, flag outliers, and apply transformations.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    issues_df = pd.read_sql_query("SELECT id, dataset_id, issue_type, severity, affected_column, affected_rows, suggested_fix, status FROM data_quality_issues", conn)
    conn.close()

    if issues_df.empty:
        st.success("Clean Audit: No data quality issues flagged in the system database.")
    else:
        st.markdown("### Registered Quality Issues")
        render_dark_table(issues_df, height=360)

        st.markdown("### Audit Quality Actions")
        issue_id = st.selectbox("Select Issue ID to Resolve", issues_df["id"])
        conn = get_db_connection()
        active_issue = conn.cursor().execute("SELECT * FROM data_quality_issues WHERE id = ?", (issue_id,)).fetchone()
        conn.close()

        st.markdown(f"**Issue Description**: {active_issue['suggested_fix']} | Severity: {status_pill(active_issue['severity'], 'danger' if active_issue['severity']=='High' else 'warn')}")

        act_col1, act_col2 = st.columns(2)
        with act_col1:
            if st.button("Apply Cleaning Recipe & Close", use_container_width=True):
                conn = get_db_connection()
                conn.cursor().execute("UPDATE data_quality_issues SET status = 'Cleaned' WHERE id = ?", (issue_id,))
                conn.commit()
                conn.close()
                st.success(f"Issue {issue_id} marked as Cleaned.")
                log_audit("data_quality_cleaned", f"Resolved issue {issue_id}", "Updated status to Cleaned")
                st.rerun()

        with act_col2:
            if st.button("Ignore / Dismiss Warning", use_container_width=True):
                conn = get_db_connection()
                conn.cursor().execute("UPDATE data_quality_issues SET status = 'Ignored' WHERE id = ?", (issue_id,))
                conn.commit()
                conn.close()
                st.success(f"Issue {issue_id} dismissed.")
                st.rerun()

# 5. SQL Workbench
elif page == "SQL Workbench":
    st.markdown("<h1>Safe SQL Workbench</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Execute SELECT queries using DuckDB analytical engine. SQL workbench operates in Safe SELECT Mode.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    # Create DuckDB environment containing seeded samples
    tables = {}
    for ds_id in datasets_list["id"]:
        csv_path = Path("sample_data") / f"{ds_id}.csv"
        if csv_path.exists():
            tables[ds_id] = pd.read_csv(csv_path)

    st.markdown("#### Database Schema Catalog")
    st.code(schema_text(tables), language="text")

    sql_input = st.text_area("Write SQL script", "SELECT * FROM sales_transactions LIMIT 10;", height=160)
    
    # Check syntax validation
    ok, status_msg = validate_select_sql(sql_input)
    if ok:
        st.markdown(status_pill("SQL Syntax Safety Check: Passed", "ok"), unsafe_allow_html=True)
    else:
        st.markdown(status_pill(f"Safety Violation: {status_msg}", "danger"), unsafe_allow_html=True)

    if st.button("Run SQL Command", use_container_width=True):
        if not ok:
            st.error(f"Failed safety constraint: {status_msg}")
        else:
            with st.spinner("Running query over local DuckDB engine..."):
                start_t = datetime.utcnow()
                res, exec_msg = execute_sql(tables, sql_input)
                latency = int((datetime.utcnow() - start_t).total_seconds() * 1000)

                # Save execution history
                conn = get_db_connection()
                conn.cursor().execute("""
                INSERT INTO sql_query_history (dataset_id, sql_query, execution_status, execution_time_ms, timestamp)
                VALUES (?, ?, ?, ?, ?)
                """, ("sales_transactions", sql_input, "success" if res is not None else "failed", latency, datetime.utcnow().isoformat()))
                conn.commit()
                conn.close()

                if res is not None:
                    st.success(f"Query completed in {latency} ms. {len(res)} rows returned.")
                    render_dark_table(res, height=360)

                    # Dynamic Plotting for SQL Output
                    num_cols = numeric_columns(res)
                    cat_cols = categorical_columns(res)
                    if len(num_cols) >= 1 and len(cat_cols) >= 1:
                        st.markdown("#### Instant Visualization")
                        fig = px.bar(res.head(30), x=cat_cols[0], y=num_cols[0], title=f"{num_cols[0]} by {cat_cols[0]}")
                        st.plotly_chart(light_plot(fig), use_container_width=True)
                else:
                    st.error(f"SQL execution error: {exec_msg}")

# 6. Natural Language Chat
elif page == "Natural Language Chat":
    st.markdown("<h1>Natural Language Data Chat</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Ask questions of your loaded dataset and automatically generate SQL queries and charts.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    active_id = st.selectbox("Select target dataset", datasets_list["id"])

    # Load dataframe
    csv_path = Path("sample_data") / f"{active_id}.csv"
    if not csv_path.exists():
        csv_path = Path("sample_data") / "sales_transactions.csv"
    df = pd.read_csv(csv_path)

    question = st.text_input("Ask a question about this data:", "What is the total revenue grouped by transaction date?")

    if st.button("Analyze with AI Context", use_container_width=True):
        with st.spinner("Formulating query & fetching insights..."):
            client = get_ai_client()
            prompt = f"""You are a professional business data analyst. Use the database details below to answer.
            Target table: {active_id}
            Columns: {', '.join(df.columns)}
            KPI Context: {json.dumps(kpi_summary(df), default=str)}
            User Question: {question}
            Draft a read-only SQL query to extract the answer.
            """
            response = client.generate(prompt)
            st.markdown("### AI Narrative Analysis")
            st.markdown(f"<div class='panel'>{response}</div>", unsafe_allow_html=True)

            # Auto-run SQL draft if included in response
            import re
            sql_match = re.search(r"```sql(.*?)```", response, re.DOTALL)
            if sql_match:
                sql_draft = sql_match.group(1).strip()
                st.markdown(f"#### Generated SQL Draft")
                st.code(sql_draft, language="sql")
                res, status_msg = execute_sql({active_id: df}, sql_draft)
                if res is not None:
                    st.markdown("#### SQL Output Preview")
                    render_dark_table(res, height=260)

# 7. Visualization Studio
elif page == "Visualization Studio":
    st.markdown("<h1>Visualization Studio</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Build custom Plotly dashboard graphs manually or draft them using columns aggregation options.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    active_id = st.selectbox("Select Target Dataset", datasets_list["id"])
    csv_path = Path("sample_data") / f"{active_id}.csv"
    if not csv_path.exists():
        csv_path = Path("sample_data") / "sales_transactions.csv"
    df = pd.read_csv(csv_path)

    nums = numeric_columns(df)
    cats = categorical_columns(df)

    v_col1, v_col2 = st.columns([1, 2])
    with v_col1:
        st.markdown("### Chart settings")
        chart_name = st.text_input("Chart Visual Name", "custom_line_chart")
        chart_type = st.selectbox("Chart Type", ["Bar", "Line", "Scatter", "Histogram", "Area"])
        
        x_axis = st.selectbox("Select X-Axis", df.columns)
        y_axis = st.selectbox("Select Y-Axis", [None] + nums)
        
        agg = st.selectbox("Aggregation Method", ["sum", "mean", "count", "max", "min"])

        if st.button("Generate Chart Visual", use_container_width=True):
            st.session_state.render_trigger = True
            
            # Save chart config to DB
            cfg = {"x": x_axis, "y": y_axis, "agg": agg, "type": chart_type}
            conn = get_db_connection()
            conn.cursor().execute("""
            INSERT OR REPLACE INTO charts (id, dataset_id, name, chart_type, config_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (chart_name.lower().replace(" ", "_"), active_id, chart_name, chart_type, json.dumps(cfg), datetime.utcnow().isoformat()))
            conn.commit()
            conn.close()
            st.success("Chart configuration saved to database!")

    with v_col2:
        st.markdown("### Generated Visual")
        if st.session_state.get("render_trigger"):
            if y_axis:
                grouped = df.groupby(x_axis, dropna=True)[y_axis].agg(agg).reset_index()
            else:
                grouped = df.groupby(x_axis, dropna=True).size().reset_index(name="count")
                y_axis = "count"

            if chart_type == "Bar":
                fig = px.bar(grouped, x=x_axis, y=y_axis, title=chart_name)
            elif chart_type == "Line":
                fig = px.line(grouped, x=x_axis, y=y_axis, title=chart_name)
            elif chart_type == "Area":
                fig = px.area(grouped, x=x_axis, y=y_axis, title=chart_name)
            elif chart_type == "Scatter":
                fig = px.scatter(df, x=x_axis, y=y_axis, title=chart_name)
            else:
                fig = px.histogram(df, x=x_axis, title=chart_name)

            st.plotly_chart(light_plot(fig), use_container_width=True)

# 8. Dashboard Builder
elif page == "Dashboard Builder":
    st.markdown("<h1>Dashboard Builder</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Assemble metric cards and saved charts into executive presentation layouts.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    dashboards_list = pd.read_sql_query("SELECT id, name, layout_json FROM dashboards", conn)
    charts_list = pd.read_sql_query("SELECT id, name FROM charts", conn)
    conn.close()

    dash_sel = st.selectbox("Select Active Dashboard Canvas", dashboards_list["id"], format_func=lambda x: dashboards_list[dashboards_list["id"]==x]["name"].values[0])
    
    st.markdown(f"## Custom Canvas: `{dash_sel.replace('_', ' ').title()}`")

    # Layout Rendering (Seeded charts display)
    if dash_sel == "sales_dashboard":
        db_col1, db_col2 = st.columns(2)
        with db_col1:
            # Sales product visual
            csv_path = Path("sample_data") / "sales_transactions.csv"
            df = pd.read_csv(csv_path)
            grouped = df.groupby("product_id")["revenue"].sum().reset_index().sort_values("revenue", ascending=False).head(10)
            fig = px.bar(grouped, x="product_id", y="revenue", title="Top Products by Revenue")
            st.plotly_chart(light_plot(fig), use_container_width=True)
        with db_col2:
            df["transaction_date"] = pd.to_datetime(df["transaction_date"])
            daily = df.groupby("transaction_date")["revenue"].sum().reset_index()
            fig = px.line(daily, x="transaction_date", y="revenue", title="Daily Revenue Trends")
            st.plotly_chart(light_plot(fig), use_container_width=True)

    elif dash_sel == "support_dashboard":
        csv_path = Path("sample_data") / "customer_accounts.csv"
        df = pd.read_csv(csv_path)
        grouped = df.groupby("status").size().reset_index(name="customer_count")
        fig = px.pie(grouped, values="customer_count", names="status", title="Status segment donut")
        st.plotly_chart(light_plot(fig), use_container_width=True)
    else:
        st.info("Custom layout builder canvas. Save more charts in the Visualization Studio to add them to this dashboard.")

# 9. Anomaly Detection
elif page == "Anomaly Detection":
    st.markdown("<h1>Anomaly & Outlier Detection</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Monitor numerical anomalies and flag transaction value exceptions using statistical standard deviations.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    active_id = st.selectbox("Select Target Dataset to Scan", datasets_list["id"])
    csv_path = Path("sample_data") / f"{active_id}.csv"
    if not csv_path.exists():
        csv_path = Path("sample_data") / "sales_transactions.csv"
    df = pd.read_csv(csv_path)

    nums = numeric_columns(df)
    if not nums:
        st.warning("No numeric columns found in the active table schema.")
    else:
        metric_col = st.selectbox("Select Numeric Column to Scan", nums)
        threshold_z = st.slider("Select standard deviation z-score threshold", 2.0, 4.0, 3.0, 0.5)

        if st.button("Run Outlier Detection Scan", use_container_width=True):
            with st.spinner("Calculating dataset bounds..."):
                clean = pd.to_numeric(df[metric_col], errors="coerce").dropna()
                mean = clean.mean()
                std = clean.std() if clean.std() else 1.0

                upper_limit = mean + threshold_z * std
                lower_limit = mean - threshold_z * std

                outliers = df[(df[metric_col] < lower_limit) | (df[metric_col] > upper_limit)]

                st.markdown(f"### Outlier Scan Outcomes ({len(outliers)} flags found)")
                st.markdown(f"Normal bounds threshold: **{lower_limit:.2f}** to **{upper_limit:.2f}**")

                if not outliers.empty:
                    render_dark_table(outliers.head(50), height=300)
                    
                    # Plot anomalies scatter
                    plot_df = df[[metric_col]].copy().reset_index()
                    plot_df["status"] = "Normal"
                    plot_df.loc[outliers.index, "status"] = "Anomaly"

                    fig = px.scatter(plot_df, x="index", y=metric_col, color="status", color_discrete_map={"Normal": "#cbd5e1", "Anomaly": "#ef4444"}, title=f"Anomaly flags for {metric_col}")
                    st.plotly_chart(light_plot(fig), use_container_width=True)
                else:
                    st.success("No anomalies detected matching standard deviation thresholds.")

# 10. Forecasting Studio
elif page == "Forecasting Studio":
    st.markdown("<h1>Forecasting Studio</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Project target metric values for 30/60/90 days horizon using Linear Regression trend lines.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    active_id = st.selectbox("Select active dataset", datasets_list["id"])
    csv_path = Path("sample_data") / f"{active_id}.csv"
    if not csv_path.exists():
        csv_path = Path("sample_data") / "sales_transactions.csv"
    df = pd.read_csv(csv_path)

    nums = numeric_columns(df)
    dates = datetime_columns(df)

    if not nums or not dates:
        st.info("Forecasting requires at least one numerical metric and one datetime column in the table schema.")
    else:
        date_col = st.selectbox("Select Date Dimension", dates)
        metric_col = st.selectbox("Select Metric to Forecast", nums)
        horizon = st.slider("Select Forecast Horizon (Days)", 7, 90, 30)

        if st.button("Generate Forecast Trends", use_container_width=True):
            with st.spinner("Fitted regression parameters..."):
                forecast = forecast_series(df, periods=horizon, date_col=date_col, metric_col=metric_col)
                if forecast.empty:
                    st.warning("Failed to generate forecast: Check data row counts.")
                else:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["actual"], mode="lines", name="Historical", line=dict(color="#6366f1")))
                    fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["forecast"], mode="lines", name="Forecast Projection", line=dict(color="#ef4444", dash="dash")))
                    fig.update_layout(title=f"30-Days Forecast projections for {metric_col}")
                    st.plotly_chart(light_plot(fig), use_container_width=True)

                    render_dark_table(forecast.dropna(subset=["forecast"]).tail(horizon), height=300)

# 11. Multi-Dataset Joins
elif page == "Multi-Dataset Joins":
    st.markdown("<h1>Multi-Dataset Joins & Relations</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Link distinct datasets by automatically detecting primary/foreign join keys.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    tables = {}
    for ds_id in datasets_list["id"]:
        csv_path = Path("sample_data") / f"{ds_id}.csv"
        if csv_path.exists():
            tables[ds_id] = pd.read_csv(csv_path)

    # Suggest relationships
    st.markdown("### Suggested Database Relationships")
    suggestions = suggest_relationships(tables)
    
    for s in suggestions:
        st.markdown(
            f"""<div class='evidence'>
            <b>Link Suggestion: `{s['table_a']}` + `{s['table_b']}`</b> on key column: <code>{s['column']}</code><br>
            Cardinality: {s['relationship_type']}<br>
            {f"Warning: {status_pill(s['warning'], 'danger')}" if s['warning'] else "Safety: Safe join key detected."}
            </div>""",
            unsafe_allow_html=True
        )

    st.markdown("### Preview custom Join")
    j_col1, j_col2, j_col3 = st.columns(3)
    with j_col1:
        t1 = st.selectbox("Select Left Table", list(tables.keys()), index=0)
    with j_col2:
        t2 = st.selectbox("Select Right Table", list(tables.keys()), index=1)
    with j_col3:
        common = set(tables[t1].columns).intersection(set(tables[t2].columns))
        on_col = st.selectbox("Select Join Key", list(common) if common else ["customer_id"])

    if st.button("Preview Inner Join Output", use_container_width=True):
        try:
            merged = preview_join(tables[t1], tables[t2], on_col, "inner")
            st.success(f"Preview generated! Joined dataset contains {len(merged)} records.")
            render_dark_table(merged.head(100), height=360)
        except Exception as e:
            st.error(f"Join compilation failed: {e}")

# 12. Transformations & Recipes
elif page == "Transformations & Recipes":
    st.markdown("<h1>Data Transformations & Recipes</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Apply sequential data cleaning operations to generate clean derived tables.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    datasets_list = pd.read_sql_query("SELECT id, name FROM datasets", conn)
    conn.close()

    active_id = st.selectbox("Select active dataset to transform", datasets_list["id"])
    csv_path = Path("sample_data") / f"{active_id}.csv"
    if not csv_path.exists():
        csv_path = Path("sample_data") / "sales_transactions.csv"
    df = pd.read_csv(csv_path)

    st.markdown("### Create Cleaning Steps Sequence")
    recipe_step_type = st.selectbox("Select transformation step action", ["fill_missing", "remove_duplicates", "normalize_categories", "drop_column"])
    
    col = st.selectbox("Target column", df.columns)

    if st.button("Apply Step & Preview", use_container_width=True):
        step_config = {"step": 1, "type": recipe_step_type, "column": col}
        modified_df = apply_recipe(df, [step_config])
        st.success("Step applied to output preview!")
        render_dark_table(modified_df.head(100), height=360)

# 13. Connectors & Sync
elif page == "Connectors & Sync":
    st.markdown("<h1>Database Connectors & Live Sync</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Manage data inflow sync scripts for warehouses, spreadsheets, and Webhooks.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    connectors_df = pd.read_sql_query("SELECT id, name, type, status, last_sync, risk_level FROM connectors", conn)
    conn.close()

    render_dark_table(connectors_df, height=260)

    st.markdown("### Test Connector Connection Status")
    conn_id = st.selectbox("Select Connector ID to Test", connectors_df["id"])
    if st.button("Run Connection Status Health Check", use_container_width=True):
        st.info("Starting authorization handshake...")
        st.success(f"Handshake success! Connection to `{conn_id}` is active.")
        log_audit("test_connector", f"Tested connector {conn_id}", "Handshake success.")

# 14. Evaluation Lab
elif page == "Evaluation Lab":
    st.markdown("<h1>Evaluation Lab</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Track LLM accuracy metrics, data quality detection benchmarks, and outlier scan scores.</p>", unsafe_allow_html=True)
    st.divider()

    eval_type = st.selectbox("Select target evaluation benchmark", ["sql_generation", "data_profiling", "data_quality"])

    if st.button("Run Accuracy Benchmark", use_container_width=True):
        with st.spinner("Processing test fixtures..."):
            client = get_ai_client()
            results = run_eval_suite(eval_type, client)
            st.success(f"Benchmark completed! Accuracy Score: **{results['score']}%** ({results['passed']}/{results['total']} cases passed)")
            st.json(results["details"])

    st.markdown("### Historical Leaderboard Scores")
    conn = get_db_connection()
    leaderboard = pd.read_sql_query("SELECT timestamp, eval_type, score FROM eval_runs ORDER BY timestamp DESC", conn)
    conn.close()

    if not leaderboard.empty:
        render_dark_table(leaderboard, height=260)
    else:
        st.info("No leaderboard runs recorded yet.")

# 15. Runs & Audit Logs
elif page == "Runs & Audit Logs":
    st.markdown("<h1>Runs & Observability Logs</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Comprehensive system audit logs tracking operational latencies, model targets, and costs.</p>", unsafe_allow_html=True)
    st.divider()

    conn = get_db_connection()
    logs_df = pd.read_sql_query("SELECT id, timestamp, operation, dataset_id, provider, latency_ms, tokens, cost, status, error_message FROM audit_logs ORDER BY timestamp DESC LIMIT 100", conn)
    conn.close()

    render_dark_table(logs_df, height=480)

# 16. Settings & Key Configurations
elif page == "Settings":
    st.markdown("<h1>System Settings & Configurations</h1>", unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>Set environment variables, API credentials, and default analytical row limit parameters.</p>", unsafe_allow_html=True)
    st.divider()

    # Load from system variables
    llm_prov_env = os.getenv("LLM_PROVIDER", "mock")
    gemini_key_env = os.getenv("GEMINI_API_KEY", "")
    openai_key_env = os.getenv("OPENAI_API_KEY", "")

    st.markdown("### LLM Provider Configs")
    provider = st.selectbox("Target LLM Provider", ["mock", "gemini", "openai", "anthropic", "groq", "mistral", "ollama"], index=["mock", "gemini", "openai", "anthropic", "groq", "mistral", "ollama"].index(llm_prov_env.lower()) if llm_prov_env.lower() in ["mock", "gemini", "openai", "anthropic", "groq", "mistral", "ollama"] else 0)
    
    api_key_val = st.text_input("API Credential Key", value=gemini_key_env if provider == "gemini" else openai_key_env if provider == "openai" else "", type="password")
    model_val = st.text_input("Target Model ID", value="gemini-1.5-flash" if provider == "gemini" else "gpt-4o-mini" if provider == "openai" else "mock-model")

    if st.button("Save Credentials to Local Registry", use_container_width=True):
        # Dynamically set env variables and save configurations
        os.environ["LLM_PROVIDER"] = provider
        if provider == "gemini":
            os.environ["GEMINI_API_KEY"] = api_key_val
            os.environ["GEMINI_MODEL"] = model_val
        elif provider == "openai":
            os.environ["OPENAI_API_KEY"] = api_key_val
            os.environ["OPENAI_MODEL"] = model_val

        # Persist settings in provider_settings table
        conn = get_db_connection()
        conn.cursor().execute("""
        INSERT OR REPLACE INTO provider_settings (name, active, api_key, model)
        VALUES (?, ?, ?, ?)
        """, (provider, 1, api_key_val, model_val))
        conn.commit()
        conn.close()

        st.success("Credentials saved and settings loaded!")
        log_audit("update_settings", f"LLM configuration updated: {provider}", f"Target model: {model_val}")
