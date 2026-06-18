# DataPilot AI — Business Data Analyst & BI Operations Workspace

**DataPilot AI** is a local-first, production-oriented AI data analyst workspace, BI dashboard automation platform, and data quality auditor. It helps users upload spreadsheets (CSV, Excel XLSX/XLS, JSON), SQLite databases, and ZIP archives, automatically profiles schemas, executes safe read-only SQL, detects operational anomalies, projects forecasts, and compiles executive-ready HTML/Markdown reports.

The project is designed to act as an automated junior data analyst + BI assistant + data quality auditor for data analysts, startup operators, e-commerce managers, researchers, and freelance developers.

---

## 1. Product positioning & Market Gap

Most modern AI analytics chatbots run simple "chat over CSV" prompts that hallucinate stats, fail on messy date/numeric columns, run unsafe SQL commands, and lack persistence. DataPilot AI addresses these gaps by implementing:
1. **Automated Profiling & Safety Verification**: Compute stats deterministically and audit SQL queries to block DDL/DML commands (DROP, DELETE, UPDATE).
2. **Local persistence**: Save query history, dataset schemas, anomalies, charts, and report templates using a local SQLite database.
3. **Multi-Provider LLM Integration**: Run in offline Mock Mode, or configure API endpoints for Gemini, OpenAI, Anthropic, Groq, Mistral, and Ollama.
4. **Data Intake to Report Export Pipeline**: Manage the full BI workflow from data uploads and cleaning recipes to dashboard visual configuration and PDF/HTML exports.

---

## 2. Mermaid Workflow Diagrams

### DataPilot AI Architecture
```mermaid
flowchart TD
    U[Business User / Analyst] --> UI[DataPilot AI Web UI]
    UI --> API[Backend API]

    API --> INTAKE[Data Intake]
    API --> PROFILE[Profiling Engine]
    API --> QUALITY[Data Quality Center]
    API --> SQL[SQL Workbench]
    API --> NLQ[Natural Language Query]
    API --> VIZ[Visualization Studio]
    API --> DASH[Dashboard Builder]
    API --> ANOMALY[Anomaly Detection]
    API --> FORECAST[Forecasting Studio]
    API --> INSIGHTS[Insight Generator]
    API --> REPORTS[Report Builder]
    API --> TRANSFORM[Transformations]
    API --> CONNECTORS[Connector Layer]
    API --> EXPORT[Export Center]
    API --> LOGS[Runs + Audit Logs]
    API --> EVALS[Evaluation Lab]
    API --> DB[(SQLite / PostgreSQL)]

    API --> DUCKDB[DuckDB / Local SQL Engine]
    API --> LLM[LLM Provider Layer]

    LLM --> GEMINI[Gemini]
    LLM --> OPENAI[OpenAI]
    LLM --> ANTHROPIC[Anthropic]
    LLM --> GROQ[Groq]
    LLM --> MISTRAL[Mistral]
    LLM --> OLLAMA[Ollama / Local]
    LLM --> MOCK[Mock Provider]
```

### Data Analysis Workflow
```mermaid
flowchart TD
    UPLOAD[Upload Dataset] --> VALIDATE[Validate File]
    VALIDATE --> PROFILE[Profile Dataset]
    PROFILE --> QUALITY[Detect Data Quality Issues]
    QUALITY --> QUERY[Ask Questions / Run SQL]
    QUERY --> VIZ[Generate Charts]
    VIZ --> ANALYZE[Detect Anomalies + Insights]
    ANALYZE --> FORECAST[Generate Forecast]
    FORECAST --> REPORT[Create Report]
    REPORT --> EXPORT[Export]
    EXPORT --> AUDIT[Write Audit Log]
```

### Natural Language to SQL Workflow
```mermaid
sequenceDiagram
    participant User
    participant UI as DataPilot UI
    participant API as Backend API
    participant Schema as Schema Context
    participant LLM as LLM Provider
    participant SQL as SQL Engine
    participant Log as Run History

    User->>UI: Ask data question
    UI->>API: Send question + dataset ID
    API->>Schema: Load schema and column profiles
    API->>LLM: Generate safe SQL
    LLM-->>API: SQL draft + explanation
    API->>SQL: Validate and execute SELECT query
    SQL-->>API: Results
    API->>Log: Save query, result, and metadata
    API-->>UI: Return answer, SQL, chart, and limitations
```

### Data Quality Workflow
```mermaid
flowchart LR
    DATA[Dataset] --> CHECKS[Quality Checks]
    CHECKS --> MISSING[Missing Values]
    CHECKS --> DUPES[Duplicates]
    CHECKS --> TYPES[Type Issues]
    CHECKS --> OUTLIERS[Outliers]
    CHECKS --> INVALID[Invalid Values]
    MISSING --> REPORT[Quality Report]
    DUPES --> REPORT
    TYPES --> REPORT
    OUTLIERS --> REPORT
    INVALID --> REPORT
    REPORT --> REVIEW[User Review / Cleaning Recipe]
```

### Report Export Workflow
```mermaid
flowchart LR
    INSIGHTS[Insights] --> BUILDER[Report Builder]
    CHARTS[Charts] --> BUILDER
    SQL[SQL Results] --> BUILDER
    FORECASTS[Forecasts] --> BUILDER
    BUILDER --> EXPORT[Export]
    EXPORT --> PDF[PDF]
    EXPORT --> MD[Markdown]
    EXPORT --> HTML[HTML]
    EXPORT --> JSON[JSON]
    EXPORT --> XLSX[Excel]
```

### Deployment Blueprint
```mermaid
flowchart TD
    DEV[Developer Machine] --> APP[DataPilot AI]
    APP --> WEB[Frontend]
    APP --> API[Backend]
    API --> DB[(SQLite Local / PostgreSQL Production)]
    API --> STORAGE[Uploads / Exports]
    API --> DUCK[DuckDB / Local SQL]
    API --> LLM[LLM Provider APIs]
    API --> LOGS[Runs + Audit Logs]

    DOCKER[Docker Compose] --> WEB
    DOCKER --> API
    DOCKER --> DB

    PROD[Production Server] --> REVERSE[Reverse Proxy]
    REVERSE --> WEB
    REVERSE --> API
```

---

## 3. Directory Layout

```text
datapilot-ai/
├── app.py                # Main Streamlit web portal
├── api_server.py         # FastAPI REST backend service
├── requirements.txt      # Dependency manifest
├── Dockerfile            # Container image file
├── docker-compose.yml    # Multi-container conductor
├── .env.example          # Environment template
├── .gitignore            # Git exclusion rules
├── src/
│   ├── analytics.py      # KPI summaries, z-score outliers, regression forecasting
│   ├── database.py       # SQLite Persistence, DB tables & query logging
│   ├── data_cleaner.py   # Suggestions & transformation recipes
│   ├── data_engine.py    # Parsers (CSV/XLSX/JSON), DuckDB engines & safe check
│   ├── eval_lab.py       # Benchmarks for NL-to-SQL, profiling, and quality checks
│   ├── llm_client.py     # Multi-provider model client adapters (Gemini, OpenAI, etc.)
│   ├── multi_dataset.py  # Key relations detector and preview joins
│   ├── report_builder.py # Automated MD/HTML report compiler
│   ├── seed_db.py        # Database seeder pre-populating mock records
│   ├── table_render.py   # Tabular rendering styles
│   └── ui_styles.py      # Premium white SaaS design system styles
├── sample_data/          # Seed transactional CSV files
└── tests/
    └── test_datapilot.py # Pytest validation suite
```

---

## 4. Quick Start & Setup

### Requirements
Ensure you have **Python 3.8+** installed.

### Local Installation
```bash
# Clone the repository
git clone https://github.com/DataPilot-AI/datapilot-ai.git
cd datapilot-ai

# Initialize virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy configuration file
cp .env.example .env
```

### Launch Web Workspace
```bash
streamlit run app.py
```

### Launch REST API backend
```bash
uvicorn api_server:app --host 0.0.0.0 --port 8000
```

---

## 5. Docker Containers execution

Compile and spin up both the Streamlit Web dashboard and the FastAPI API server backend:
```bash
docker compose up --build
```
- **Streamlit UI**: `http://localhost:8501`
- **FastAPI Endpoints**: `http://localhost:8000`
- **API Health Check**: `http://localhost:8000/health`

---

## 6. Configured Environment Variables

Create a `.env` file containing:
```env
APP_MODE=local
MOCK_MODE=true # Toggle true to run without external paid keys

LLM_PROVIDER=mock

GEMINI_API_KEY=your_gemini_key
GEMINI_MODEL=gemini-1.5-flash

OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o-mini

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

---

## 7. REST API Endpoints Usage Examples

### cURL
```bash
# Check service health
curl -X GET http://localhost:8000/health

# Trigger quality scan on customer_accounts dataset
curl -X POST http://localhost:8000/api/datasets/customer_accounts/quality-check

# Execute a safe SELECT query
curl -X POST http://localhost:8000/api/datasets/sales_transactions/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT product_id, SUM(revenue) FROM sales_transactions GROUP BY product_id LIMIT 5"}'
```

### Python
```python
import requests

# Execute safe SQL workbench query
url = "http://localhost:8000/api/datasets/sales_transactions/query"
payload = {"sql": "SELECT MAX(revenue) FROM sales_transactions;"}
res = requests.post(url, json=payload).json()
print("Max Revenue:", res["data"])
```

### JavaScript / Node.js
```javascript
// Check dataset quality issues
fetch("http://localhost:8000/api/datasets/sales_transactions/quality-check", {
  method: "POST"
})
  .then(res => res.json())
  .then(data => console.log("Quality Score Summary:", data));
```

---

## 8. Development & Testing Suite

Verify dataset parsing, query logic, outliers, transformations, and persistence:
```bash
pytest
```

---

## 9. Security & SQL Safety model
- **Read-Only Enforcements**: The platform inspects all SQL commands prior to executing them on DuckDB, blocking non-SELECT queries (DROP, INSERT, DELETE, ALTER, etc.).
- **Local Isolation**: Uploaded files and database credentials remain on your local server. No cloud data leakage occurs in Mock Mode.
- **Sensitive Masking**: Settings credentials and secret tokens are redacted in logs and obscured in settings panels.
