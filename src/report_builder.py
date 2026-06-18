from __future__ import annotations

import json
from datetime import datetime
from typing import Any
import pandas as pd


def generate_report_markdown(
    report_type: str,
    dataset_name: str,
    df: pd.DataFrame,
    profile: dict[str, Any],
    kpis: dict[str, Any],
    anomalies: list[dict[str, Any]] = None,
    forecast: pd.DataFrame = None,
    sql_used: str = None,
    provider: str = "mock",
    model: str = "mock-model"
) -> str:
    timestamp = datetime.utcnow().isoformat()
    rows = len(df)
    cols = len(df.columns)
    quality = profile.get("quality_score", 100.0)
    missing = profile.get("missing_cells", 0)
    dupes = profile.get("duplicate_rows", 0)

    anom_count = len(anomalies) if anomalies else 0
    forecast_note = "No active forecast generated."
    if forecast is not None and not forecast.empty:
        forecast_note = f"Active forecast model compiled for next 30 days based on {len(forecast) - 30} historical training points."

    # Select title template
    titles = {
        "executive": "Executive Business Summary",
        "quality": "Data Quality Audit Report",
        "sales": "Sales & Revenue Analysis Report",
        "marketing": "Marketing Performance & ROI Report",
        "finance": "Financial Ledger Variance Report",
        "operations": "Operations Metrics Briefing",
        "forecast": "Time-Series Forecasting Report",
        "anomaly": "Anomaly Investigation Summary",
        "custom": "Custom Analytics Workspace Report",
    }
    title = titles.get(report_type.lower(), "Executive Summary Report")

    md = f"""# {title}
**DataPilot AI Platform** | *Confidential Business Intelligence Document*

---

## 1. Document Metadata
* **Generated At**: {timestamp} UTC
* **Dataset Target**: `{dataset_name}`
* **Records Profiled**: {rows:,} rows, {cols:,} columns
* **Reasoning Engine**: {provider.upper()} ({model})
* **Security Constraints**: Read-Only SQL Safe Mode active

---

## 2. Dataset Overview & Data Quality Assessment
Overall, the dataset contains **{rows:,}** total records. The calculated Data Quality score is **{quality}%**.

* **Missing cells detected**: {missing:,}
* **Exact duplicates**: {dupes:,}
* **Anomaly flags detected**: {anom_count}

### Column Breakdown:
"""
    for col in profile.get("columns_profile", []):
        md += f"- `{col['column']}` ({col['role']}): {col['missing_pct']}% missing, {col['unique']} unique keys.\n"

    md += f"""
---

## 3. Key Performance Indicators (KPIs)
Here is the computed KPI summaries from the `{dataset_name}` context:

```json
{json.dumps(kpis, indent=2, default=str)}
```

---

## 4. Anomalies & Critical Issues
"""
    if anomalies:
        md += "| Column | Date/Row | Value | Severity | Method | Explanation |\n"
        md += "|---|---|---|---|---|---|\n"
        for a in anomalies[:10]:
            md += f"| `{a.get('column', a.get('metric', ''))}` | {a.get('row_index', a.get('date_or_row', ''))} | {a.get('value')} | {a.get('severity')} | {a.get('method')} | {a.get('explanation')} |\n"
    else:
        md += "*No significant exceptions or outliers were detected in this run.*"

    md += f"""

---

## 5. Forecasting & Future Trend Analysis
{forecast_note}
"""
    if forecast is not None and not forecast.empty:
        md += "\n| Date | Historical Value | Forecast Projection |\n"
        md += "|---|---|---|\n"
        # Display sample points
        hist_sample = forecast.dropna(subset=["actual"]).tail(3)
        for _, r in hist_sample.iterrows():
            md += f"| {pd.to_datetime(r['date']).strftime('%Y-%m-%d')} | {r['actual']:.2f} | - |\n"
        fut_sample = forecast.dropna(subset=["forecast"]).head(5)
        for _, r in fut_sample.iterrows():
            md += f"| {pd.to_datetime(r['date']).strftime('%Y-%m-%d')} | - | **{r['forecast']:.2f}** |\n"

    md += f"""

---

## 6. Strategic Recommendations
1. **Deduplicate Keys**: Address duplicate elements in the data quality center before sharing summaries with leadership.
2. **Review Anomalies**: Cross-check outlier records to ensure billing spikes or inventory count drops are not technical entry logs issues.
3. **Automate Sync**: Configure mock/live database connectors to move away from manual XLSX uploads.

---

## 7. Assumptions, Limitations, & Reproducibility Notes
* **AI Provider Note**: Narratives and generated suggestions are compiled by localized models or mock services. Verify outputs before client presentation.
* **SQL Safe Mode Query**:
```sql
{sql_used or "SELECT * FROM " + dataset_name + " LIMIT 100;"}
```
* **Limitation Warning**: Forecasting models assume future trend lines align with historical linear trends. Seasonality and holiday spikes are not represented in linear regression limits.
"""

    return md


def markdown_to_html(title: str, markdown_content: str) -> str:
    # Basic markdown parser to produce clean styled HTML for printing
    html_lines = []
    in_code = False
    in_table = False

    # Standard styling
    style = """
    <style>
        body { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; color: #1f2937; line-height: 1.6; max-width: 800px; margin: 40px auto; padding: 0 20px; background-color: #ffffff; }
        h1 { font-size: 2rem; border-bottom: 2px solid #3b82f6; padding-bottom: 10px; color: #111827; }
        h2 { font-size: 1.4rem; color: #1f2937; margin-top: 30px; border-bottom: 1px solid #e5e7eb; padding-bottom: 5px; }
        h3 { font-size: 1.1rem; color: #374151; }
        hr { border: 0; border-top: 1px solid #e5e7eb; margin: 30px 0; }
        code { font-family: Courier, monospace; background-color: #f3f4f6; padding: 2px 6px; border-radius: 4px; font-size: 0.9em; }
        pre { background-color: #f3f4f6; padding: 15px; border-radius: 8px; overflow-x: auto; border: 1px solid #e5e7eb; }
        pre code { background-color: transparent; padding: 0; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 0.95em; }
        th { background-color: #f9fafb; border-bottom: 2px solid #e5e7eb; padding: 10px; text-align: left; font-weight: bold; }
        td { border-bottom: 1px solid #e5e7eb; padding: 10px; }
        tr:hover { background-color: #f9fafb; }
        ul { padding-left: 20px; }
        li { margin-bottom: 6px; }
        .meta-box { background-color: #f3f4f6; border-left: 4px solid #3b82f6; padding: 15px; border-radius: 0 8px 8px 0; margin-bottom: 20px; }
        @media print {
            body { margin: 20px; font-size: 12pt; }
            pre, table { page-break-inside: avoid; }
        }
    </style>
    """

    html_lines.append(f"<!DOCTYPE html>\n<html>\n<head>\n<title>{title}</title>\n{style}\n</head>\n<body>")

    for line in markdown_content.split("\n"):
        line = line.rstrip()

        # Handle Code Block
        if line.startswith("```"):
            if in_code:
                html_lines.append("</code></pre>")
                in_code = False
            else:
                html_lines.append("<pre><code>")
                in_code = True
            continue

        if in_code:
            html_lines.append(line)
            continue

        # Handle tables
        if line.startswith("|"):
            if "---" in line:
                continue
            cols = [c.strip() for c in line.split("|")[1:-1]]
            if not in_table:
                html_lines.append("<table>")
                html_lines.append("<thead><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr></thead><tbody>")
                in_table = True
            else:
                html_lines.append("<tr>" + "".join(f"<td>{c}</td>" for c in cols) + "</tr>")
            continue
        else:
            if in_table:
                html_lines.append("</tbody></table>")
                in_table = False

        # Headings
        if line.startswith("# "):
            html_lines.append(f"<h1>{line[2:]}</h1>")
        elif line.startswith("## "):
            html_lines.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith("### "):
            html_lines.append(f"<h3>{line[4:]}</h3>")
        # Horizontal rule
        elif line == "---":
            html_lines.append("<hr/>")
        # List
        elif line.startswith("- ") or line.startswith("* "):
            html_lines.append(f"<ul><li>{line[2:]}</li></ul>")
        # Paragraph
        elif line.strip():
            # Check for bolding and code quotes in paragraph
            parsed_line = line
            # Simple bold parse
            parsed_line = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", parsed_line)
            # Simple code parse
            parsed_line = re.sub(r"`(.*?)`", r"<code>\1</code>", parsed_line)
            html_lines.append(f"<p>{parsed_line}</p>")

    if in_table:
        html_lines.append("</tbody></table>")
    html_lines.append("</body>\n</html>")
    return "\n".join(html_lines)
import re
