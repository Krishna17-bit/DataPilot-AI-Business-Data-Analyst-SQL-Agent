# DataPilot AI — Business Data Analyst + SQL Agent

DataPilot AI is a local Streamlit data analyst workspace for messy CSV, Excel, JSON, and SQLite files. It profiles datasets, creates KPI dashboards, runs safe DuckDB SQL, detects anomalies, performs forecasting, segments business data, and exports audit-ready reports.

## Features

- CSV, Excel, JSON, SQLite upload
- Multi-table workspace
- SQL-safe normalized table and column names
- DuckDB read-only SQL Lab
- SELECT/WITH-only SQL validation
- Data quality score
- Missing value and duplicate detection
- Column profiling and type inference
- KPI dashboard
- Correlation scan
- IQR outlier detection
- Time-series forecasting
- Segment/group analysis
- Numeric clustering
- Ask-data narrative mode when API is configured
- Executive report generation
- Audit JSON export
- Active table CSV export
- Profile CSV export
- SQL audit log
- Dark black/white UI with orange and blue accents

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Optional AI reasoning

Open `.env` and add your local key:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-pro
```

The UI does not display provider/model names. Static analysis, SQL, profiling, charts, anomaly detection, segmentation, and exports work even without an API key.

## Test quickly

1. Run the app.
2. Keep **Use included sample business dataset** checked.
3. Click **Run data analysis**.
4. Open **Data Health**, **KPI Dashboard**, **SQL Lab**, **Anomaly Detection**, **Forecasting**, and **Executive Report**.

## Important security note

Never push your real `.env` file. This repo includes `.env.example` only. The `.gitignore` protects `.env`, `.venv`, outputs, logs, and local secrets.

## Suggested GitHub description

AI business data analyst and SQL agent for CSV, Excel, JSON, and SQLite files with data profiling, DuckDB SQL, KPI dashboards, anomaly detection, forecasting, segmentation, executive reports, and audit-ready exports.
