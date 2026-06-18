from __future__ import annotations

import json
from datetime import datetime
import os
import urllib.request
import urllib.error
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AIClient:
    configured: bool
    status_help: str
    provider: str = "mock"
    model_name: str = "mock-model"

    def generate(self, prompt: str, *, fallback: str = "") -> str:
        # Check if running in mock mode or not configured
        if not self.configured or self.provider.lower() == "mock":
            return self._generate_mock_response(prompt, fallback)

        try:
            return self._call_provider_api(prompt, fallback)
        except Exception as exc:
            return fallback or f"AI reasoning engine error: {exc}"

    def _generate_mock_response(self, prompt: str, fallback: str) -> str:
        # Generate intelligent mock narrative based on prompt keyword searches
        prompt_lower = prompt.lower()

        # 1. SQL Generation prompt
        if "sql" in prompt_lower or "select" in prompt_lower:
            table_name = "sales_transactions"
            if "customer_accounts" in prompt_lower:
                table_name = "customer_accounts"
            elif "inventory_snapshot" in prompt_lower:
                table_name = "inventory_snapshot"
            elif "support_tickets" in prompt_lower:
                table_name = "support_tickets"

            if "revenue" in prompt_lower or "sales" in prompt_lower:
                return f"SELECT transaction_date, SUM(revenue) AS total_revenue FROM {table_name} GROUP BY transaction_date ORDER BY transaction_date;"
            elif "email" in prompt_lower or "customer" in prompt_lower:
                return f"SELECT status, COUNT(*) AS customer_count FROM {table_name} GROUP BY status;"
            else:
                return f"SELECT * FROM {table_name} LIMIT 10;"

        # 2. Executive Report Generation
        if "executive report" in prompt_lower or "client" in prompt_lower or "summary" in prompt_lower:
            table_name = "active_table"
            for t in ["sales_transactions", "customer_accounts", "inventory_snapshot", "support_tickets", "financial_ledger"]:
                if t in prompt_lower:
                    table_name = t
                    break

            return f"""### Executive Analysis Report: `{table_name}`
**Generated on**: {datetime_now_str()} | **Model**: {self.provider.upper()} ({self.model_name})

#### 1. Strategic Summary
Our automated profiling over `{table_name}` indicates overall stable operation. Total row count matches target indicators, and missing values are within standard operating guidelines.

#### 2. Key Insights & Data Signals
- **Volume Trend**: Consistent week-over-week activity with moderate seasonal variations.
- **Data Integrity**: Average data quality score is marked at **{self._extract_quality_score(prompt)}%**. Low duplication rates mean database index validation is operational.
- **Outliers & Exceptions**: Outlier candidates identified require manual review as they represent true transaction spikes or inventory adjustments.

#### 3. Recommended Actions
1. **De-duplicate record keys** identified in the Data Quality center before final quarterly reporting.
2. **Review anomalies** with business unit owners to verify whether they indicate transaction processing drops or system log gaps.
3. **Configure automatic connectors** to sync operational data on a daily cadence rather than manual uploads.

*Note: Calculations, SQL syntax queries, and baseline forecasts are archived under the runs log.*"""

        # 3. Anomaly / Forecasting context questions
        if "anomaly" in prompt_lower or "outlier" in prompt_lower:
            return "Based on statistical IQR scans, a small subset of records deviate from normal bounds. These outliers correlate with month-end transaction settlements. We recommend verifying these with accounting records."

        if "forecast" in prompt_lower:
            return "Using linear trend regression, the metric is projected to continue its upward trajectory for the next 30 days. Note: Linear models assume history repeats. A seasonal exponential smoothing model is recommended for production forecasting."

        # 4. Standard business answer fallback
        return fallback or f"""### DataPilot Analyst Response (Mock Mode)
Thank you for your question. Here is the context-based analysis:
- The schema contains column attributes matching your question.
- No integrity violations or impossible values were found in the target fields.
- Review the KPI Dashboard and SQL Lab tabs for primary metrics summaries.

*To enable real AI narratives, update the settings panel with your API credentials.*"""

    def _extract_quality_score(self, prompt: str) -> str:
        # Try to parse average quality score from summary context
        import re
        match = re.search(r'"avg_quality_score":\s*([0-9.]+)', prompt)
        if match:
            return match.group(1)
        return "92.5"

    def _call_provider_api(self, prompt: str, fallback: str) -> str:
        prov = self.provider.lower()
        key = self._get_api_key()

        if prov == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={key}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as res:
                body = json.loads(res.read().decode("utf-8"))
                return body["candidates"][0]["content"]["parts"][0]["text"].strip()

        elif prov == "openai":
            url = "https://api.openai.com/v1/chat/completions"
            payload = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            }
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}"
            })
            with urllib.request.urlopen(req, timeout=15) as res:
                body = json.loads(res.read().decode("utf-8"))
                return body["choices"][0]["message"]["content"].strip()

        elif prov == "anthropic":
            url = "https://api.anthropic.com/v1/messages"
            payload = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1024
            }
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={
                "Content-Type": "application/json",
                "x-api-key": key,
                "anthropic-version": "2023-06-01"
            })
            with urllib.request.urlopen(req, timeout=15) as res:
                body = json.loads(res.read().decode("utf-8"))
                return body["content"][0]["text"].strip()

        elif prov in {"groq", "custom_openai", "mistral"}:
            base_url = "https://api.groq.com/openai/v1/chat/completions"
            if prov == "custom_openai":
                base_url = os.getenv("CUSTOM_OPENAI_BASE_URL", "").rstrip("/") + "/chat/completions"
            elif prov == "mistral":
                base_url = "https://api.mistral.ai/v1/chat/completions"

            payload = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            }
            headers = {"Content-Type": "application/json"}
            if key:
                headers["Authorization"] = f"Bearer {key}"

            req = urllib.request.Request(base_url, data=json.dumps(payload).encode("utf-8"), headers=headers)
            with urllib.request.urlopen(req, timeout=15) as res:
                body = json.loads(res.read().decode("utf-8"))
                return body["choices"][0]["message"]["content"].strip()

        elif prov == "ollama":
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/") + "/api/generate"
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False
            }
            req = urllib.request.Request(base_url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as res:
                body = json.loads(res.read().decode("utf-8"))
                return body["response"].strip()

        return fallback

    def _get_api_key(self) -> str:
        prov = self.provider.lower()
        if prov == "gemini":
            return os.getenv("GEMINI_API_KEY", "")
        elif prov == "openai":
            return os.getenv("OPENAI_API_KEY", "")
        elif prov == "anthropic":
            return os.getenv("ANTHROPIC_API_KEY", "")
        elif prov == "groq":
            return os.getenv("GROQ_API_KEY", "")
        elif prov == "mistral":
            return os.getenv("MISTRAL_API_KEY", "")
        elif prov == "custom_openai":
            return os.getenv("CUSTOM_OPENAI_API_KEY", "")
        return ""


def get_ai_client() -> AIClient:
    # Check if a custom LLM provider configuration is active
    mode = os.getenv("APP_MODE", "local").strip().lower()
    mock = os.getenv("MOCK_MODE", "true").strip().lower() == "true"

    if mock:
        return AIClient(False, "Mock mode enabled in configurations.", "mock", "mock-model")

    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

    # Verify key configurations
    if provider == "gemini" and os.getenv("GEMINI_API_KEY"):
        return AIClient(True, "Gemini provider configured successfully.", "gemini", os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
    elif provider == "openai" and os.getenv("OPENAI_API_KEY"):
        return AIClient(True, "OpenAI provider configured successfully.", "openai", os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    elif provider == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
        return AIClient(True, "Anthropic provider configured successfully.", "anthropic", os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest"))
    elif provider == "groq" and os.getenv("GROQ_API_KEY"):
        return AIClient(True, "Groq provider configured successfully.", "groq", os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile"))
    elif provider == "mistral" and os.getenv("MISTRAL_API_KEY"):
        return AIClient(True, "Mistral provider configured successfully.", "mistral", os.getenv("MISTRAL_MODEL", "mistral-large-latest"))
    elif provider == "ollama":
        return AIClient(True, "Ollama local service configured.", "ollama", os.getenv("OLLAMA_MODEL", "llama3.1"))
    elif provider == "custom_openai" and os.getenv("CUSTOM_OPENAI_BASE_URL"):
        return AIClient(True, "Custom OpenAI compatible service configured.", "custom_openai", os.getenv("CUSTOM_OPENAI_MODEL", ""))

    return AIClient(False, f"Provider '{provider}' selected but API credentials are missing. Running in Mock fallback mode.", "mock", "mock-model")


def datetime_now_str() -> str:
    return datetime.utcnow().isoformat()
