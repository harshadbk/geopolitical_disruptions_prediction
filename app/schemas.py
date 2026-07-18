from typing import Any, List, Optional
from pydantic import BaseModel, Field


class ArticleIn(BaseModel):
    title: str
    description: Optional[str] = ""
    content: Optional[str] = ""
    author: Optional[str] = None
    source: Optional[str] = None
    publishedAt: Optional[str] = None
    url: Optional[str] = None
    image: Optional[str] = None


class AnalysisResponse(BaseModel):
    summary: str
    country: str
    event_type: str
    risk_level: str
    risk_score: int = Field(ge=0, le=100)
    confidence: int = Field(ge=0, le=100)
    affected_regions: List[str]
    affected_shipping_routes: List[str]
    affected_suppliers: List[str]
    possible_market_impact: str
    short_term_prediction: str
    long_term_prediction: str
    reasoning: str


class PredictionResponse(BaseModel):
    supply_disruption_probability: int
    oil_price_probability: int
    shipping_delay_probability: int
    india_import_risk: int


class DashboardResponse(BaseModel):
    overall_risk: int
    high_risk_news: int
    average_confidence: int
    highest_risk_country: str
    highest_risk_route: str
    oil_price_prediction: str
    supply_disruption_probability: str
