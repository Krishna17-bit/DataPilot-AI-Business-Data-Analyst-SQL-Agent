from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AIClient:
    configured: bool
    status_help: str
    model_name: str = ""

    def generate(self, prompt: str, *, fallback: str = "") -> str:
        if not self.configured:
            return fallback or "Local analysis completed. Add your API key in .env to enable narrative reasoning."
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))
            model = genai.GenerativeModel(self.model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-pro"))
            response = model.generate_content(prompt)
            text = getattr(response, "text", "") or ""
            return text.strip() or fallback
        except Exception as exc:
            return fallback or f"AI narrative unavailable locally: {exc}"


def get_ai_client() -> AIClient:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-pro").strip()
    if key and key != "your_gemini_api_key_here":
        return AIClient(True, "AI reasoning is configured locally. Static analysis still runs first.", model)
    return AIClient(False, "Add your local API key in .env to enable narrative data reasoning. The app still works in local analytics mode.", model)
