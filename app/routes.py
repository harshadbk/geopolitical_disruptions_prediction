import logging
from typing import Any, List

from fastapi import APIRouter, HTTPException

from app.models import AnalysisResult
from app.schemas import AnalysisResponse, DashboardResponse, PredictionResponse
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


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/news/latest")
async def latest_news() -> List[dict[str, Any]]:
    return []


@router.get("/news/high-risk")
async def high_risk_news() -> List[dict[str, Any]]:
    return []


@router.get("/risk-score")
async def risk_score() -> dict[str, Any]:
    return {"score": 0, "level": "unknown"}


@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard() -> DashboardResponse:
    return DashboardResponse(
        overall_risk=92,
        high_risk_news=14,
        average_confidence=91,
        highest_risk_country="Iran",
        highest_risk_route="Strait of Hormuz",
        oil_price_prediction="+7%",
        supply_disruption_probability="94%",
    )


@router.get("/predictions")
async def predictions() -> PredictionResponse:
    return PredictionResponse(
        supply_disruption_probability=94,
        oil_price_probability=91,
        shipping_delay_probability=88,
        india_import_risk=96,
    )


@router.get("/summary")
async def summary() -> dict[str, Any]:
    return {
        "executive_alert": build_executive_alert(94, "Iran", "Strait of Hormuz"),
        "explanation": build_explanation_bullets(94, "Iran", "Strait of Hormuz"),
    }


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(article: dict[str, Any]) -> AnalysisResponse:
    analysis = await llm_service.analyze_article(article)
    seriousness = generate_seriousness_score(article)
    predictions = build_predictions(analysis, seriousness)
    return AnalysisResponse(**analysis, **predictions)
