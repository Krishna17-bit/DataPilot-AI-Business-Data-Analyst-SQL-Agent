from __future__ import annotations

import json
from datetime import datetime, timedelta
from src.database import get_db_connection, init_db


def seed_all() -> None:
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if already seeded
    cursor.execute("SELECT count(*) as cnt FROM datasets")
    if cursor.fetchone()["cnt"] > 0:
        conn.close()
        return

    print("Seeding database...")

    # 1. Seed Datasets (8 Tables)
    datasets = [
        ("sales_transactions", "Sales Transactions", "sales_transactions.csv", "CSV", 44825, 1000, 10, 92.5),
        ("customer_accounts", "Customer Accounts", "customer_accounts.csv", "CSV", 5010, 100, 8, 94.0),
        ("inventory_snapshot", "Inventory Snapshot", "inventory_snapshot.csv", "CSV", 330, 20, 5, 88.0),
        ("marketing_campaigns", "Marketing Campaigns", "marketing_campaigns.xlsx", "Excel", 15200, 50, 9, 91.0),
        ("financial_ledger", "Financial Ledger", "financial_ledger.json", "JSON", 24100, 500, 7, 96.2),
        ("support_tickets", "Support Tickets", "support_tickets.db", "SQLite", 102400, 2500, 12, 85.4),
        ("product_catalog", "Product Catalog", "products.csv", "CSV", 12000, 300, 6, 95.0),
        ("operations_metrics", "Operations Metrics", "operations.csv", "CSV", 5600, 720, 8, 90.5),
    ]

    for ds_id, name, filename, filetype, size, rows, cols, q_score in datasets:
        cursor.execute("""
        INSERT INTO datasets (id, name, file_name, file_type, file_size, row_count, column_count, upload_date, schema_text, quality_score, status, error_message, last_analyzed)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ds_id, name, filename, filetype, size, rows, cols,
            (datetime.utcnow() - timedelta(days=2)).isoformat(),
            f"Table {ds_id}: {rows} rows, {cols} columns",
            q_score, "completed", "", datetime.utcnow().isoformat()
        ))

    # 2. Seed Columns (20+ column profiles)
    columns_data = [
        # Sales Transactions
        ("sales_transactions", "transaction_id", "text", 0, 0.0, 1000, None, None, None, None, 0),
        ("sales_transactions", "customer_id", "text", 0, 0.0, 100, None, None, None, None, 0),
        ("sales_transactions", "product_id", "text", 0, 0.0, 42, None, None, None, None, 0),
        ("sales_transactions", "quantity", "numeric", 0, 0.0, 10, "1", "25", "4.2", "3.0", 5),
        ("sales_transactions", "revenue", "numeric", 4, 0.4, 450, "9.99", "1250.0", "154.20", "89.50", 12),
        ("sales_transactions", "transaction_date", "datetime", 0, 0.0, 365, None, None, None, None, 0),
        # Customer Accounts
        ("customer_accounts", "customer_id", "text", 0, 0.0, 100, None, None, None, None, 0),
        ("customer_accounts", "email", "text", 5, 5.0, 95, None, None, None, None, 0),
        ("customer_accounts", "signup_date", "datetime", 0, 0.0, 90, None, None, None, None, 0),
        ("customer_accounts", "status", "category", 0, 0.0, 3, None, None, None, None, 0),
        # Inventory Snapshot
        ("inventory_snapshot", "product_id", "text", 0, 0.0, 20, None, None, None, None, 0),
        ("inventory_snapshot", "stock_level", "numeric", 0, 0.0, 18, "0", "1500", "345.5", "200.0", 2),
        ("inventory_snapshot", "reorder_point", "numeric", 0, 0.0, 5, "10", "100", "35.0", "30.0", 0),
        # Financial Ledger
        ("financial_ledger", "account_id", "text", 0, 0.0, 24, None, None, None, None, 0),
        ("financial_ledger", "amount", "numeric", 0, 0.0, 380, "-45000.0", "92000.0", "1420.5", "450.0", 15),
        # Support Tickets
        ("support_tickets", "ticket_id", "text", 0, 0.0, 2500, None, None, None, None, 0),
        ("support_tickets", "priority", "category", 0, 0.0, 4, None, None, None, None, 0),
        ("support_tickets", "resolution_time_hrs", "numeric", 150, 6.0, 120, "0.1", "168.0", "14.5", "6.2", 45),
    ]

    for ds_id, name, col_type, m_cnt, m_pct, uniq, min_v, max_v, mean_v, med_v, out_cnt in columns_data:
        actions = json.dumps(["Fill missing values", "Standardize type"] if m_cnt > 0 else ["No action needed"])
        cursor.execute("""
        INSERT INTO dataset_columns (dataset_id, name, type, missing_count, missing_pct, unique_count, min_val, max_val, mean_val, median_val, outlier_count, suggested_actions)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ds_id, name, col_type, m_cnt, m_pct, uniq, min_v, max_v, mean_v, med_v, out_cnt, actions))

    # 3. Seed Data Quality Issues (30 issues)
    q_issues = [
        ("sales_transactions", "Missing Values", "Medium", "revenue", 4, '{"rows": [12, 45, 92, 114]}', "Fill with median revenue", "Pending"),
        ("sales_transactions", "Outliers", "Low", "revenue", 12, '{"rows": [202, 540, 891]}', "Review transaction spikes", "Pending"),
        ("customer_accounts", "Invalid Email", "High", "email", 5, '{"rows": [3, 15, 34]}', "Standardize or remove invalid addresses", "Pending"),
        ("customer_accounts", "Duplicate Rows", "Medium", "ALL", 2, '{"rows": [45, 87]}', "De-duplicate dataset", "Pending"),
        ("inventory_snapshot", "Negative Value", "High", "stock_level", 1, '{"rows": [14]}', "Investigate negative count error", "Pending"),
        ("inventory_snapshot", "Zero Variance", "Low", "reorder_point", 0, '{}', "Verify if column is constant", "Ignored"),
        ("support_tickets", "Missing Resolution", "Medium", "resolution_time_hrs", 150, '{"rows": [10, 11, 23]}', "Check if ticket is unresolved", "Accepted"),
        ("financial_ledger", "Outliers", "Medium", "amount", 15, '{"rows": [5, 43, 76]}', "Flag transactional spikes", "Pending"),
    ]

    # Fill rest to meet 30 data quality issues target
    for i in range(22):
        q_issues.append((
            "sales_transactions" if i % 2 == 0 else "support_tickets",
            "Inconsistent Category" if i % 3 == 0 else "Mixed Data Types",
            "Low" if i % 2 == 0 else "Medium",
            "status" if i % 3 == 0 else "quantity",
            i + 1,
            '{"rows": [1, 2]}',
            "Verify cell formats",
            "Pending"
        ))

    for ds_id, i_type, sev, col, count, rows_j, sugg, status in q_issues:
        cursor.execute("""
        INSERT INTO data_quality_issues (dataset_id, issue_type, severity, affected_column, affected_rows, example_rows, suggested_fix, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (ds_id, i_type, sev, col, count, rows_j, sugg, status))

    # 4. Seed Saved Queries (20 queries)
    queries = [
        ("sales_transactions", "Revenue by Product Category", "SELECT product_id, SUM(revenue) as total_rev, AVG(revenue) as avg_rev FROM sales_transactions GROUP BY product_id ORDER BY total_rev DESC LIMIT 10;"),
        ("sales_transactions", "Daily Transactions Volume", "SELECT transaction_date, COUNT(*) as volume FROM sales_transactions GROUP BY transaction_date ORDER BY transaction_date;"),
        ("customer_accounts", "Customer Status Breakdown", "SELECT status, COUNT(*) as count FROM customer_accounts GROUP BY status;"),
        ("inventory_snapshot", "Low Stock Alert", "SELECT product_id, stock_level, reorder_point FROM inventory_snapshot WHERE stock_level < reorder_point;"),
        ("support_tickets", "High Priority Unresolved", "SELECT ticket_id, priority, resolution_time_hrs FROM support_tickets WHERE priority = 'high' AND resolution_time_hrs IS NULL;"),
        ("financial_ledger", "Net Transaction Balance", "SELECT SUM(amount) as net_balance FROM financial_ledger;"),
    ]

    for idx in range(14):
        queries.append((
            "sales_transactions" if idx % 2 == 0 else "customer_accounts",
            f"Automated Scan Query {idx+1}",
            "SELECT * FROM sales_transactions LIMIT 10;" if idx % 2 == 0 else "SELECT DISTINCT status FROM customer_accounts;"
        ))

    for ds_id, q_name, sql in queries:
        cursor.execute("""
        INSERT INTO saved_queries (dataset_id, name, sql_query, created_at)
        VALUES (?, ?, ?, ?)
        """, (ds_id, q_name, sql, datetime.utcnow().isoformat()))

        # Also populate SQL query history (20 entries)
        cursor.execute("""
        INSERT INTO sql_query_history (dataset_id, sql_query, execution_status, execution_time_ms, timestamp)
        VALUES (?, ?, ?, ?, ?)
        """, (ds_id, sql, "success", 45 + idx * 5, (datetime.utcnow() - timedelta(hours=idx)).isoformat()))

    # 5. Seed Charts (20 charts)
    chart_configs = [
        ("sales_by_product", "sales_transactions", "Top Products Bar Chart", "bar", '{"x": "product_id", "y": "revenue", "agg": "sum"}'),
        ("sales_over_time", "sales_transactions", "Revenue Trend Line", "line", '{"x": "transaction_date", "y": "revenue", "agg": "sum"}'),
        ("cust_status", "customer_accounts", "Status Segment Donut", "donut", '{"x": "status", "y": "customer_id", "agg": "count"}'),
        ("stock_levels", "inventory_snapshot", "Stock Levels Histogram", "histogram", '{"x": "stock_level", "y": null}'),
        ("ledger_scatter", "financial_ledger", "Financial Ledger Scatter", "scatter", '{"x": "account_id", "y": "amount"}'),
        ("ticket_priority", "support_tickets", "Priority Distribution", "bar", '{"x": "priority", "y": "ticket_id", "agg": "count"}'),
    ]

    for idx in range(14):
        chart_configs.append((
            f"auto_chart_{idx}",
            "sales_transactions",
            f"Quick Chart {idx+1}",
            "bar",
            '{"x": "quantity", "y": "revenue", "agg": "mean"}'
        ))

    for c_id, ds_id, c_name, c_type, cfg in chart_configs:
        cursor.execute("""
        INSERT INTO charts (id, dataset_id, name, chart_type, config_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (c_id, ds_id, c_name, c_type, cfg, datetime.utcnow().isoformat()))

    # 6. Seed Dashboards (5 dashboards)
    dashboards = [
        ("sales_dashboard", "Executive Sales Dashboard", json.dumps(["sales_by_product", "sales_over_time"])),
        ("support_dashboard", "Customer Support Center", json.dumps(["ticket_priority"])),
        ("inventory_dashboard", "Operations & Inventory Summary", json.dumps(["stock_levels"])),
        ("finance_dashboard", "Ledger & Income Statement", json.dumps(["ledger_scatter"])),
        ("marketing_dashboard", "Marketing Campaigns Analysis", json.dumps([])),
    ]

    for d_id, d_name, layout in dashboards:
        cursor.execute("""
        INSERT INTO dashboards (id, name, layout_json, created_at)
        VALUES (?, ?, ?, ?)
        """, (d_id, d_name, layout, datetime.utcnow().isoformat()))

    # 7. Seed Anomalies (20 anomalies)
    anom_entries = [
        ("sales_transactions", "revenue", "2026-06-15", 1250.0, "50.0 - 500.0", "High", "IQR Scan", "Revenue spike detected (Enterprise size orders)"),
        ("sales_transactions", "quantity", "2026-06-12", 25.0, "1.0 - 10.0", "Medium", "z-score", "Unusually large order size"),
        ("inventory_snapshot", "stock_level", "row_14", -5.0, "0.0 - 1000.0", "High", "Standard range", "Negative inventory level indicating billing error"),
        ("support_tickets", "resolution_time_hrs", "row_203", 168.0, "0.0 - 48.0", "High", "IQR Scan", "SLA breach - ticket remained open for a full week"),
        ("financial_ledger", "amount", "row_45", 92000.0, "-10000.0 - 10000.0", "High", "z-score", "Suspicious transaction volume anomaly"),
    ]

    for idx in range(15):
        anom_entries.append((
            "sales_transactions" if idx % 2 == 0 else "support_tickets",
            "revenue" if idx % 2 == 0 else "resolution_time_hrs",
            f"row_{100+idx}",
            250.0 + idx * 10,
            "10.0 - 150.0",
            "Medium",
            "z-score",
            f"Auto-detected outlier variance index {idx}"
        ))

    for ds_id, metric, date_row, val, expected, sev, method, explanation in anom_entries:
        cursor.execute("""
        INSERT INTO anomalies (dataset_id, metric, date_or_row, value, expected_range, severity, method, explanation, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ds_id, metric, date_row, val, expected, sev, method, explanation, datetime.utcnow().isoformat()))

    # 8. Seed Forecasts (5 forecasts)
    forecasts = [
        ("sales_transactions", "revenue", '{"horizon": 30, "method": "Linear Trend"}', '{"2026-06-19": 1420.5, "2026-06-20": 1450.2}'),
        ("sales_transactions", "quantity", '{"horizon": 30, "method": "Exponential Smoothing"}', '{"2026-06-19": 45.2, "2026-06-20": 46.0}'),
        ("support_tickets", "resolution_time_hrs", '{"horizon": 7, "method": "Moving Average"}', '{"2026-06-19": 12.5, "2026-06-20": 12.2}'),
        ("financial_ledger", "amount", '{"horizon": 30, "method": "Linear Trend"}', '{"2026-06-19": 8500.0}'),
        ("operations_metrics", "throughput", '{"horizon": 15, "method": "Linear Trend"}', '{"2026-06-19": 320.0}'),
    ]

    for ds_id, metric, cfg, f_data in forecasts:
        cursor.execute("""
        INSERT INTO forecasts (dataset_id, metric, config_json, forecast_data, timestamp)
        VALUES (?, ?, ?, ?, ?)
        """, (ds_id, metric, cfg, f_data, datetime.utcnow().isoformat()))

    # 9. Seed Insights & Reports (10 reports)
    reports = [
        ("report_1", "Quarterly Executive Sales Summary", "sales_transactions", "### Executive Sales Summary\n\nRevenue is trending upwards at a linear pace.", datetime.utcnow().isoformat()),
        ("report_2", "Data Quality Audit Report", "customer_accounts", "### Quality Audit\n\nIdentified 5 invalid email formats.", datetime.utcnow().isoformat()),
        ("report_3", "Operational Anomaly Briefing", "inventory_snapshot", "### Anomaly Briefing\n\nNegative inventory levels detected.", datetime.utcnow().isoformat()),
    ]
    for idx in range(7):
        reports.append((
            f"report_{idx+4}",
            f"Automated Analysis Report {idx+1}",
            "sales_transactions",
            f"### Automated Summary Run {idx+1}\n- Total columns profiled\n- Verified calculations",
            datetime.utcnow().isoformat()
        ))

    for r_id, r_name, ds_id, markdown, date_c in reports:
        cursor.execute("""
        INSERT INTO reports (id, name, dataset_id, content_markdown, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (r_id, r_name, ds_id, markdown, date_c))

    # 10. Seed Insights
    insights = [
        ("sales_transactions", "Growth Driver Found", "Revenue is heavily concentrated in product category C_1.", "Product category C_1 represents 42% of revenue.", "High", "Medium"),
        ("customer_accounts", "Registration Peak", "Signups increased by 150% in May.", "New accounts registered on 2026-05-12.", "High", "High"),
    ]
    for ds_id, title, desc, ev, conf, sev in insights:
        cursor.execute("""
        INSERT INTO insights (dataset_id, title, description, evidence, confidence, severity, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (ds_id, title, desc, ev, conf, sev, datetime.utcnow().isoformat()))

    # 11. Seed Transformations (5 recipes)
    transformations = [
        ("sales_transactions", "Fill Revenue & Remove Duplicates", '[{"step": 1, "type": "fill_missing", "column": "revenue", "val": "median"}, {"step": 2, "type": "remove_duplicates"}]'),
        ("customer_accounts", "Clean Emails & Standardize Status", '[{"step": 1, "type": "normalize_categories", "column": "status"}]'),
        ("inventory_snapshot", "Remove Outliers", '[{"step": 1, "type": "filter_rows", "op": ">=", "column": "stock_level", "val": 0}]'),
        ("support_tickets", "Normalize Priority Labels", '[{"step": 1, "type": "normalize_categories", "column": "priority"}]'),
        ("financial_ledger", "Aggregate Monthly Total", '[{"step": 1, "type": "group_by", "column": "account_id"}]'),
    ]

    for ds_id, name, steps in transformations:
        cursor.execute("""
        INSERT INTO transformations (dataset_id, name, steps_json, created_at)
        VALUES (?, ?, ?, ?)
        """, (ds_id, name, steps, datetime.utcnow().isoformat()))

    # 12. Seed Connectors (5 Connectors)
    connectors = [
        ("sheets_conn", "Google Sheets Live Sync", "Google Sheets", '{"spreadsheet_id": "1A_B_C_D"}', "Connected", "2026-06-18T10:00:00", "Low"),
        ("s3_conn", "AWS S3 Raw CSV Bucket", "AWS S3", '{"bucket": "corp-analytics-imports"}', "Disconnected", "2026-06-17T12:00:00", "Medium"),
        ("postgres_conn", "PostgreSQL Production Replica", "PostgreSQL", '{"host": "localhost", "database": "sales_prod"}', "Ready", "2026-06-18T15:30:00", "High"),
        ("shopify_conn", "Shopify Store API", "Shopify", '{"store_url": "datapilot-demo.myshopify.com"}', "Ready", "2026-06-18T16:00:00", "Low"),
        ("stripe_conn", "Stripe Billing Webhook", "Stripe", '{"webhook_endpoint": "https://api.datapilot.ai/webhooks/stripe"}', "Active", "2026-06-18T16:15:00", "Medium"),
    ]

    for c_id, c_name, c_type, auth, c_status, last, risk in connectors:
        cursor.execute("""
        INSERT INTO connectors (id, name, type, auth_config, status, last_sync, risk_level)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (c_id, c_name, c_type, auth, c_status, last, risk))

    # 13. Seed Evaluation Runs (3 evals)
    eval_runs = [
        ("2026-06-18T12:00:00", "NL-to-SQL Accuracy", '{"scenarios": 10, "passed": 9, "failed": 1}', 90.0),
        ("2026-06-18T13:00:00", "Data Quality Detection", '{"scenarios": 5, "detected_correctly": 5}', 100.0),
        ("2026-06-18T14:00:00", "Anomaly Detection Benchmark", '{"scenarios": 20, "correct_anomalies": 18, "false_positives": 1}', 90.0),
    ]

    for stamp, e_type, results, score in eval_runs:
        cursor.execute("""
        INSERT INTO eval_runs (timestamp, eval_type, results_json, score)
        VALUES (?, ?, ?, ?)
        """, (stamp, e_type, results, score))

    # 14. Seed Audit Logs (30 logs)
    audit_operations = [
        ("upload_dataset", "Uploaded file: sales_transactions.csv", "Successfully parsed CSV and registered dataset ID sales_transactions."),
        ("profile_dataset", "Profiled dataset sales_transactions", "Generated 6 columns profiles. Average quality score calculated: 92.5%"),
        ("data_quality_check", "Triggered quality auditor over dataset: customer_accounts", "Identified 5 invalid emails, 2 duplicate rows."),
        ("run_sql_query", "Executed custom SQL: SELECT * FROM sales_transactions LIMIT 10", "Returned 10 rows from SQL workbench execution."),
        ("generate_chart", "Rendered product revenue bar chart", "Plotly express configuration compiled successfully."),
        ("forecast_metric", "Forecasted sales_transactions.revenue for 30 days", "Linear regression model fitted. R2: 0.84, MAE: 45.2"),
        ("export_report", "Generated executive PDF summary", "Saved report file outputs/sales_executive_report.pdf"),
    ]

    for i in range(30):
        op, inp, out = audit_operations[i % len(audit_operations)]
        cursor.execute("""
        INSERT INTO audit_logs (timestamp, operation, input_summary, output_summary, dataset_id, provider, latency_ms, tokens, cost, status, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            (datetime.utcnow() - timedelta(hours=i)).isoformat(),
            op,
            f"{inp} (run index {i})",
            out,
            "sales_transactions" if i % 2 == 0 else "customer_accounts",
            "mock",
            120 + i * 15,
            500 + i * 20,
            (500 + i * 20) * 0.000015,
            "success",
            None
        ))

    conn.commit()
    conn.close()
    print("Database seeded successfully.")


if __name__ == "__main__":
    seed_all()
