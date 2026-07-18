import logging
from typing import Any, List

from fastapi import APIRouter

from app.schemas import AnalysisResponse, ArticleIn, DashboardResponse, PredictionResponse
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.news_service import NewsService
from app.services.scoring_service import build_executive_alert, build_explanation_bullets, build_predictions, generate_seriousness_score
from app.services.vector_service import VectorService

logger = logging.getLogger(__name__)
router = APIRouter()

news_service = NewsService()
llm_service = LLMService()
embedding_service = EmbeddingService()
vector_service = VectorService()

NEWS_STORE: List[dict[str, Any]] = [
    {
        "title": "Iran sanctions and Hormuz tensions raise crude oil import concerns",
        "description": "Analysts warn that escalating maritime threats near the Strait of Hormuz could disrupt oil flows.",
        "content": "Fresh military activity near the Strait of Hormuz has raised concern over tanker traffic and crude import reliability.",
        "author": "Reuters",
        "source": "Reuters",
        "publishedAt": "2026-07-17T10:00:00Z",
        "url": "https://example.com/iran-hormuz",
        "image": "https://example.com/image1.jpg",
    },
    {
        "title": "OPEC+ output decision influences Brent and WTI pricing",
        "description": "Energy traders monitor OPEC+ production plans after new supply guidance from member states.",
        "content": "A surprise production decision by OPEC+ is supporting energy market volatility and affecting global crude benchmarks.",
        "author": "Bloomberg",
        "source": "Bloomberg",
        "publishedAt": "2026-07-16T14:30:00Z",
        "url": "https://example.com/opec-plus",
        "image": "https://example.com/image2.jpg",
    },
    {
        "title": "Red Sea shipping disruption pushes energy logistics costs higher",
        "description": "Container and oil tanker rerouting is increasing shipping delays and insurance costs in the region.",
        "content": "The Red Sea disruption is affecting energy trade lanes and increasing the cost of moving crude and LNG."
        ,
        "author": "FT",
        "source": "Financial Times",
        "publishedAt": "2026-07-15T09:15:00Z",
        "url": "https://example.com/red-sea",
        "image": "https://example.com/image3.jpg",
    },
]


def _prepare_article(article: dict[str, Any]) -> dict[str, Any]:
    return {
        **article,
        "title": article.get("title", "Untitled article"),
        "description": article.get("description", ""),
        "content": article.get("content", ""),
    }


async def _analyze_and_store(article: dict[str, Any]) -> dict[str, Any]:
    prepared = _prepare_article(article)
    analysis = await llm_service.analyze_article(prepared)
    seriousness = generate_seriousness_score(prepared)
    predictions = build_predictions(analysis, seriousness, article_text=" ".join([prepared.get("title", ""), prepared.get("description", ""), prepared.get("content", "")]))
    prepared["analysis"] = analysis
    prepared["seriousness"] = seriousness
    prepared["predictions"] = predictions
    prepared["embedding"] = embedding_service.embed_text(" ".join([prepared.get("title", ""), prepared.get("description", ""), prepared.get("content", "")]))
    await vector_service.store_article(prepared)
    NEWS_STORE.insert(0, prepared)
    return prepared


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/news/latest")
async def latest_news() -> List[dict[str, Any]]:
    return list(reversed(NEWS_STORE))


@router.get("/news/high-risk")
async def high_risk_news() -> List[dict[str, Any]]:
    return [item for item in reversed(NEWS_STORE) if item.get("analysis", {}).get("risk_score", 0) >= 80]


@router.get("/risk-score")
async def risk_score() -> dict[str, Any]:
    if not NEWS_STORE:
        return {"score": 0, "level": "unknown"}
    latest = NEWS_STORE[-1]
    risk = latest.get("analysis", {}).get("risk_score", 0)
    return {"score": risk, "level": "high" if risk >= 80 else "medium" if risk >= 50 else "low"}


@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard() -> DashboardResponse:
    items = [item for item in NEWS_STORE if item.get("analysis")]
    if not items:
        return DashboardResponse(
            overall_risk=0,
            high_risk_news=0,
            average_confidence=0,
            highest_risk_country="N/A",
            highest_risk_route="N/A",
            oil_price_prediction="0%",
            supply_disruption_probability="0%",
        )

    highest = max(items, key=lambda item: item.get("analysis", {}).get("risk_score", 0))
    avg_confidence = round(sum(item.get("analysis", {}).get("confidence", 0) for item in items) / len(items))
    high_risk_count = sum(1 for item in items if item.get("analysis", {}).get("risk_score", 0) >= 80)
    return DashboardResponse(
        overall_risk=highest.get("analysis", {}).get("risk_score", 0),
        high_risk_news=high_risk_count,
        average_confidence=avg_confidence,
        highest_risk_country=highest.get("analysis", {}).get("country", "N/A"),
        highest_risk_route=highest.get("analysis", {}).get("affected_shipping_routes", ["N/A"])[0],
        oil_price_prediction=f"+{max(0, highest.get('predictions', {}).get('oil_price_probability', 0) - 70)}%",
        supply_disruption_probability=f"{highest.get('predictions', {}).get('supply_disruption_probability', 0)}%",
    )


@router.get("/predictions")
async def predictions() -> PredictionResponse:
    if not NEWS_STORE:
        return PredictionResponse(supply_disruption_probability=0, oil_price_probability=0, shipping_delay_probability=0, india_import_risk=0)
    latest = NEWS_STORE[0]
    preds = latest.get("predictions", {})
    return PredictionResponse(
        supply_disruption_probability=preds.get("supply_disruption_probability", 0),
        oil_price_probability=preds.get("oil_price_probability", 0),
        shipping_delay_probability=preds.get("shipping_delay_probability", 0),
        india_import_risk=preds.get("india_import_risk", 0),
    )


@router.get("/summary")
async def summary() -> dict[str, Any]:
    if not NEWS_STORE:
        return {"executive_alert": "No intelligence available yet.", "explanation": []}
    latest = NEWS_STORE[0]
    analysis = latest.get("analysis", {})
    return {
        "executive_alert": build_executive_alert(analysis.get("risk_score", 0), analysis.get("country", "Global"), analysis.get("affected_shipping_routes", ["Global"])[0] if analysis.get("affected_shipping_routes") else "Global"),
        "explanation": build_explanation_bullets(analysis.get("risk_score", 0), analysis.get("country", "Global"), analysis.get("affected_shipping_routes", ["Global"])[0] if analysis.get("affected_shipping_routes") else "Global"),
    }


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(article: ArticleIn) -> AnalysisResponse:
    prepared = _prepare_article(article.model_dump())
    analysis = await llm_service.analyze_article(prepared)
    seriousness = generate_seriousness_score(prepared)
    predictions = build_predictions(analysis, seriousness, article_text=" ".join([prepared.get("title", ""), prepared.get("description", ""), prepared.get("content", "")]))
    return AnalysisResponse(**analysis, **predictions)


@router.post("/news/demo")
async def add_demo_news(article: ArticleIn) -> dict[str, Any]:
    return await _analyze_and_store(article.model_dump())
