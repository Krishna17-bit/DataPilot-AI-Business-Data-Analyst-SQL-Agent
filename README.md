# DataPilot AI

Local data profiling, SQL analysis and operational reporting.

## Business problem

Operations teams need to inspect inconsistent imports, run repeatable analysis, and retain enough context to explain a result.

## Intended users

Business analysts, operations leads and analytics engineers.

## Implemented capabilities

Spreadsheet and SQLite ingestion, table profiling, constrained DuckDB queries, forecasting, Markdown reporting and local history.

## System architecture

```mermaid
flowchart LR
    Source[Business files] --> Intake[Data engine and pandas]
    Intake --> Profile[Schema and quality profile]
    Intake --> Query[Restricted DuckDB session]
    Intake --> Forecast[Forecasting]
    Query --> Report[Report builder]
    Forecast --> Report
    Workspace[Streamlit or FastAPI] --> History[(SQLite workspace history)]
```

## Technology stack

Python, Streamlit, FastAPI, pandas, DuckDB, SQLGlot, SQLite and scikit-learn.

## Repository structure

`src/` contains data, analytics and reports. `app.py` and `api_server.py` are the entry points. `examples/` provides a small CSV and a terminal driver.

## Quick start

From a fresh clone, activate a Python virtual environment before installing dependencies. The terminal examples below use separate shell commands from the same start directory unless the snippet changes directory.

```bash
python -m pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1
```

## Reproducible demonstration

Run from the project directory containing the installed source. For the repositories with a nested app, follow the working directory shown in the command.

```bash
python -m examples.demo
```

### Example input and output

The [ten-row sales input](examples/synthetic_sales.csv) yields revenue of 750 for North and 800 for South. The demonstration prints the profile row count, grouped SQL totals and a Markdown brief. Forecasting uses the synthetic trend.

## Testing

Install pytest if your project requirements did not already install it.

```bash
python -m pytest -q
```

## Security and privacy

Queries use a single SELECT or UNION with a result cap. The engine disables external file and network access and extension autoloading, limits memory and threads, and disables temp spill. The application stages selected data in a private temporary DuckDB directory and reopens the database in read-only mode before user SQL runs. It cleans up the directory on normal exit and exceptions. An interrupted process may leave temporary data on disk. Uploaded data and stored query history can be sensitive. Review model-provider data flows before enabling them.

## Deployment boundaries

Run on a workstation with sample data. Review Compose port mappings and isolate the app before exposing it to other users.

## Known limitations

SQL checks and engine settings are defence in depth. The demo has no per-query deadline or tenant isolation. Linear forecasts do not model seasonality.

## Roadmap

Add deadline enforcement, deeper handling of untrusted imports, and end-to-end audit history coverage.

## License

No standalone license file was found in this checkout.
