import asyncio
import logging
from typing import Any, List

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class NewsService:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self.client = client or httpx.AsyncClient(timeout=20.0)
        self.keywords = [
            "crude oil",
            "oil import",
            "oil export",
            "India crude",
            "India refinery",
            "Brent crude",
            "WTI",
            "OPEC",
            "OPEC+",
            "Saudi Arabia oil",
            "Iran sanctions",
            "Hormuz",
            "Strait of Hormuz",
            "Red Sea",
            "Bab-el-Mandeb",
            "oil tanker",
            "shipping disruption",
            "maritime attack",
            "energy crisis",
            "oil supply chain",
            "diesel",
            "petrol",
            "LNG",
            "natural gas",
            "energy security",
        ]

    async def fetch_latest_news(self) -> List[dict[str, Any]]:
        if not settings.NEWS_API_KEY:
            logger.warning("NEWS_API_KEY is missing; returning empty dataset.")
            return []

        query = " OR ".join(self.keywords)
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": query,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 50,
            "apiKey": settings.NEWS_API_KEY,
        }

        logger.info("Fetching news from NewsAPI")
        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            payload = response.json()
            articles = payload.get("articles", [])
            logger.info("News fetched: %s articles", len(articles))
            return articles
        except Exception as exc:  # pragma: no cover - defensive path
            logger.exception("Failed to fetch news: %s", exc)
            return []

    async def close(self) -> None:
        await self.client.aclose()
