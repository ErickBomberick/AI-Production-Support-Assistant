import json
import os

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY lipsește din fișierul .env")

genai.configure(api_key=GOOGLE_API_KEY)

model = genai.GenerativeModel(GEMINI_MODEL)


def analyze_support_ticket(
    title: str,
    description: str,
    error_log: str | None = None,
    affected_module: str | None = None,
) -> dict:
    prompt = f"""
You are an AI Production Support Assistant for a software company.

Analyze the following support ticket and return ONLY valid JSON.
Do not include markdown.
Do not include explanations outside JSON.

Ticket title:
{title}

Ticket description:
{description}

Affected module:
{affected_module or "Not provided"}

Error log:
{error_log or "Not provided"}

Return JSON with this exact structure:
{{
  "category": "billing | authentication | permissions | performance | frontend | backend | database | integration | reporting | unknown",
  "priority": "low | medium | high | critical",
  "team": "frontend | backend | database | devops | support | product | unknown",
  "confidence": 0.0,
  "customer_impact": "short explanation",
  "likely_cause": "short technical explanation",
  "missing_information": ["item 1", "item 2"],
  "internal_summary": "short summary for internal team",
  "recommended_actions": ["action 1", "action 2", "action 3"],
  "customer_reply": "professional reply to the customer in Romanian"
}}

Rules:
- If users cannot access, pay, generate invoices, or production is broken, priority should be at least high.
- If the error mentions 500, exception, database, timeout, or null reference, usually assign backend/database/devops depending on context.
- If information is missing, add it to missing_information.
- Customer reply must be polite, clear, and not too technical.
- Use Romanian for all human-readable text values.
- Keep category, priority and team values in English exactly as allowed above.
"""

    response = model.generate_content(prompt)
    raw_text = response.text.strip()

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        cleaned = raw_text.replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)