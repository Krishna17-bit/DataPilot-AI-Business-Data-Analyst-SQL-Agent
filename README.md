# DataPilot AI — Business Data Analyst + SQL Agent

**DataPilot AI** is a local-first business data analyst and SQL workspace for messy CSV, Excel, JSON, and SQLite files. It helps users profile datasets, create KPI dashboards, run safe DuckDB SQL, detect anomalies, perform forecasting, segment business data, and export audit-ready reports from one clean Streamlit interface.

The tool is designed for analysts, founders, operations teams, agencies, freelancers, finance teams, e-commerce teams, and small businesses that need fast business intelligence without setting up a heavy BI platform.

---

## Why DataPilot AI Exists

Business teams often keep important information in spreadsheets, exported reports, CSV files, customer lists, sales data, support exports, finance sheets, and small databases. These files are usually messy and difficult to analyze quickly.

Common problems include:

- Missing values
- Duplicate records
- Inconsistent column names
- Unclear date formats
- No KPI dashboard
- No SQL interface
- No automated report
- Hidden outliers and anomalies
- Manual spreadsheet work
- No audit trail of analysis steps

**DataPilot AI turns raw business data into a structured analysis workspace.**

Instead of manually cleaning spreadsheets, writing SQL from scratch, and building charts one by one, users can upload data and immediately inspect quality, explore KPIs, run safe SQL, detect anomalies, create forecasts, compare segments, and export reports.

---

## Key Capabilities

### 1. Multi-Format Data Upload

DataPilot AI supports common business data formats:

- CSV
- Excel `.xlsx`
- Excel `.xls`
- JSON
- SQLite `.sqlite`
- SQLite `.db`

Users can upload their own files or test the app using the included sample business dataset.

---

### 2. Multi-Table Workspace

The app can work with multiple uploaded tables in one analysis session.

It automatically creates SQL-safe names for tables and columns so users can query messy spreadsheet headers without worrying about spaces, symbols, or inconsistent naming.

Example:

```text
Original column: Total Revenue ($)
SQL-safe column: total_revenue
```

---

### 3. Data Profiling

DataPilot AI automatically profiles the active table and generates a structured overview.

It detects:

- Row count
- Column count
- Column names
- Column data types
- Numeric columns
- Categorical columns
- Date-like columns
- Missing values
- Duplicate rows
- Unique values
- Top values
- Numeric summaries
- Minimum and maximum values
- Mean, median, and standard deviation

This gives users an immediate understanding of dataset quality and structure.

---

### 4. Data Quality Score

The app calculates a practical data quality score based on:

- Missing value percentage
- Duplicate row percentage
- Completeness
- Usable column types
- Dataset structure

Example output:

```text
Data quality score: 87%
Rows analyzed: 5,000
Columns analyzed: 18
Missing values: 2.3%
Duplicate rows: 14
```

This helps users decide whether the dataset is ready for analysis or needs cleaning first.

---

### 5. KPI Dashboard

DataPilot AI creates a KPI dashboard from the active table.

Depending on the available columns, it can summarize:

- Total revenue
- Average revenue
- Total profit
- Average order value
- Customer count
- Transaction count
- Quantity sold
- Inventory count
- Margin signals
- Numeric totals
- Category-level performance
- Time-based trends

Charts are generated using Plotly for interactive exploration.

---

### 6. Safe DuckDB SQL Lab

The built-in SQL Lab lets users run analytical SQL directly on uploaded CSV, Excel, JSON, or SQLite data.

The app uses DuckDB, which is fast and well-suited for local analytics.

Example query:

```sql
SELECT region, SUM(revenue) AS total_revenue
FROM sales_transactions
GROUP BY region
ORDER BY total_revenue DESC;
```

The SQL Lab supports:

- Filtering
- Grouping
- Aggregation
- Sorting
- Joins across uploaded tables
- Common table expressions
- Result preview
- SQL audit logging

---

### 7. Read-Only SQL Protection

DataPilot AI is designed to be safe for local analysis and public demo use.

Allowed SQL:

- `SELECT`
- `WITH`

Blocked SQL:

- `DROP`
- `DELETE`
- `UPDATE`
- `INSERT`
- `ALTER`
- `CREATE`
- `TRUNCATE`
- `MERGE`
- `REPLACE`
- destructive multi-statement SQL

This prevents accidental modification or deletion of data.

---

### 8. Ask Data Narrative Mode

Users can ask natural-language questions about the active dataset.

Example questions:

```text
Which region has the highest revenue?
Why did profit drop?
Which products are underperforming?
What are the biggest anomalies?
Which customer segment looks most valuable?
Summarize this table for a business user.
```

When an API key is configured, DataPilot AI can generate a more detailed narrative answer using the local data profile and analysis context.

The UI does not display provider or model names.

---

### 9. Anomaly Detection

DataPilot AI detects unusual numeric values using IQR-based outlier logic.

It can surface unusual values in columns such as:

- Revenue
- Profit
- Cost
- Quantity
- Discount
- Inventory
- Margin
- Order value

Useful for:

- Finance checks
- Sales analysis
- Inventory monitoring
- Fraud-like pattern review
- Business operations review

---

### 10. Correlation Analysis

The app scans numeric relationships between columns.

This helps identify patterns such as:

- Revenue vs profit
- Cost vs margin
- Discount vs revenue
- Quantity vs sales
- Inventory vs reorder risk
- Customer value vs order count

Correlation results help users understand which metrics move together.

---

### 11. Forecasting

If the dataset contains a date column and a numeric metric, DataPilot AI can generate a simple time-series forecast.

Potential use cases:

- Revenue forecasting
- Sales forecasting
- Order forecasting
- Inventory planning
- Demand trend analysis
- Monthly performance planning

The forecasting module is intentionally lightweight and suitable for quick business exploration.

---

### 12. Segment Analysis

DataPilot AI can group business data by categorical fields such as:

- Region
- Product
- Category
- Customer segment
- Channel
- Status
- City
- Department
- Sales representative
- Plan type

It can calculate segment-level metrics such as:

- Count
- Sum
- Average
- Minimum
- Maximum
- Total revenue
- Total profit
- Average order value

This helps users identify top-performing and underperforming business segments.

---

### 13. Numeric Clustering

The app includes basic numeric clustering to group similar records based on numeric features.

This can help identify:

- High-value customer groups
- Low-margin transaction groups
- Similar product groups
- Operational patterns
- Unusual clusters

This is useful for exploratory business analysis.

---

### 14. Executive Report Generator

DataPilot AI can generate an executive-style report from the active analysis.

The report includes:

- Executive summary
- Dataset overview
- Data quality notes
- KPI observations
- Anomaly highlights
- Forecast notes
- Segment insights
- Recommended next steps

Reports can be downloaded as Markdown.

---

### 15. Export Center

The app supports multiple exports for client delivery, audit trails, and internal reporting.

Exports include:

- Active table CSV
- Data profile CSV
- Executive report Markdown
- Audit JSON
- SQL audit log

These outputs make the tool useful for freelance delivery and client-facing demos.

---

## Example Use Cases

### Sales Analysis

Upload a sales CSV and analyze revenue, profit, order value, regional performance, and monthly trends.

### Customer Analysis

Upload customer account data and identify customer segments, high-value customers, churn-risk groups, or incomplete records.

### Inventory Review

Upload inventory data and detect low-stock items, reorder risks, unusual inventory changes, or category-level stock patterns.

### Finance Review

Upload transactions or expense data and find duplicates, missing fields, unusual values, or suspicious outliers.

### Operations Reporting

Upload operational exports and generate KPIs, segment summaries, charts, and an executive report.

### Freelance Client Delivery

Use the tool as a demo for AI data analyst systems, spreadsheet automation, SQL assistants, BI dashboards, and reporting automation.

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Data processing | Pandas |
| SQL engine | DuckDB |
| Charts | Plotly |
| Excel support | openpyxl |
| Environment variables | python-dotenv |
| Optional AI reasoning | Gemini API |
| Export formats | CSV, JSON, Markdown |
| Styling | Custom dark UI with orange and blue accents |

---

## Project Structure

```text
DataPilot-AI-Business-Data-Analyst-SQL-Agent/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── run_windows.bat
├── run_mac_linux.sh
│
├── sample_data/
│   └── sample business dataset
│
├── src/
│   ├── ai_client.py
│   ├── data_loader.py
│   ├── profiler.py
│   ├── sql_engine.py
│   ├── anomaly.py
│   ├── forecasting.py
│   ├── segmentation.py
│   ├── reporting.py
│   ├── export_utils.py
│   └── ui_styles.py
│
└── outputs/
    └── generated local exports
```

---

## Run Locally

### Windows

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

---

## Optional AI Reasoning Setup

The app works without an API key for:

- data upload
- profiling
- data health checks
- KPI dashboard
- SQL Lab
- anomaly detection
- forecasting
- segmentation
- exports

For AI narrative summaries and Ask Data mode, open `.env` and add:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-pro
```
---

## Quick Test

1. Run the app.
2. Keep **Use included sample business dataset** checked.
3. Click **Run data analysis**.
4. Open **Data Health**.
5. Open **KPI Dashboard**.
6. Open **SQL Lab** and run the default query.
7. Open **Anomaly Detection**.
8. Open **Forecasting**.
9. Open **Segment Analysis**.
10. Open **Executive Report**.
11. Download exports from **Export Center**.

---

## Example SQL Queries

### Revenue by Region

```sql
SELECT region, SUM(revenue) AS total_revenue
FROM sales_transactions
GROUP BY region
ORDER BY total_revenue DESC;
```

### Top Products by Profit

```sql
SELECT product, SUM(profit) AS total_profit
FROM sales_transactions
GROUP BY product
ORDER BY total_profit DESC
LIMIT 10;
```

### Monthly Revenue Trend

```sql
SELECT
    DATE_TRUNC('month', order_date) AS month,
    SUM(revenue) AS monthly_revenue
FROM sales_transactions
GROUP BY month
ORDER BY month;
```

### Customer Segments

```sql
SELECT segment, COUNT(*) AS customer_count
FROM customer_accounts
GROUP BY segment
ORDER BY customer_count DESC;
```

### Inventory Reorder Risk

```sql
SELECT product, stock_quantity, reorder_level
FROM inventory_snapshot
WHERE stock_quantity <= reorder_level
ORDER BY stock_quantity ASC;
```

---

## Supported File Types

| File Type | Supported |
|---|---|
| CSV | Yes |
| XLSX | Yes |
| XLS | Yes |
| JSON | Yes |
| SQLite | Yes |
| DB | Yes |

---

## Safety and Privacy

DataPilot AI is designed as a local-first analysis workspace.

- Uploaded files are processed locally.
- Outputs are stored locally.
- API keys are loaded from `.env`.
- `.env` should never be committed.
- The app does not require a hosted database.
- Core analysis works without external AI calls.

## Roadmap

Possible future improvements:

- PDF report export
- PowerPoint report export
- Google Sheets connector
- Postgres connector
- MySQL connector
- Role-based dashboard templates
- Advanced forecasting models
- Natural-language chart builder
- Scheduled report generation
- Saved analysis sessions
- Docker deployment
- FastAPI backend
- Authentication layer
- Semantic metrics dictionary

---

## Disclaimer

DataPilot AI is an analytical assistant. It is designed to speed up business data exploration, reporting, and decision support. Users should validate important financial, legal, operational, or business decisions with original records and domain experts.

## Author

Built as a local-first AI business data analyst and SQL workspace for portfolio, freelance, and client-grade analytics automation use cases.
