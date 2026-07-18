import json
import logging
from typing import Any

import httpx

from app.config import settings
from app.prompts import ANALYSIS_PROMPT

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self.client = client or httpx.AsyncClient(timeout=30.0)

    async def analyze_article(self, article: dict[str, Any]) -> dict[str, Any]:
        if not settings.GROQ_API_KEY:
            logger.warning("GROQ_API_KEY is missing; using heuristic analysis.")
            return self._fallback_analysis(article)

        prompt = f"{ANALYSIS_PROMPT}\nArticle:\n{article.get('title', '')}\n{article.get('description', '')}\n{article.get('content', '')}"
        payload = {
            "messages": [
                {"role": "system", "content": "You are a geopolitical risk analyst."},
                {"role": "user", "content": prompt},
            ],
            "model": settings.GROQ_MODEL,
            "temperature": 0.2,
        }

        try:
            response = await self.client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            message = data["choices"][0]["message"]["content"]
            parsed = json.loads(message)
            logger.info("LLM analysis completed for article: %s", article.get("title"))
            return parsed
        except Exception as exc:  # pragma: no cover - defensive path
            logger.exception("LLM analysis failed: %s", exc)
            return self._fallback_analysis(article)

    def _fallback_analysis(self, article: dict[str, Any]) -> dict[str, Any]:
        title = (article.get("title") or "").lower()
        risk_score = 60
        if any(term in title for term in ["sanction", "war", "attack", "hormuz", "red sea", "opec"]):
            risk_score = 85
        return {
            "summary": (article.get("title") or "No summary"),
            "country": "Unknown",
            "event_type": "energy_market",
            "risk_level": "medium" if risk_score < 80 else "high",
            "risk_score": risk_score,
            "confidence": 70,
            "affected_regions": ["Global"],
            "affected_shipping_routes": ["Global"],
            "affected_suppliers": ["Unknown"],
            "possible_market_impact": "Potential volatility",
            "short_term_prediction": "Short-term volatility likely",
            "long_term_prediction": "Markets may stabilize over time",
            "reasoning": "Fallback heuristic analysis used due to unavailable LLM access.",
        }

    async def close(self) -> None:
        await self.client.aclose()
