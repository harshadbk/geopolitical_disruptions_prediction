from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class NewsArticle:
    title: str
    description: str
    content: str
    author: Optional[str] = None
    source: Optional[str] = None
    published_at: Optional[str] = None
    url: Optional[str] = None
    image: Optional[str] = None
    embedding: Optional[List[float]] = None
    analysis: Optional[dict[str, Any]] = None
    predictions: Optional[dict[str, Any]] = None
    seriousness: Optional[dict[str, Any]] = None
    created_at: Optional[str] = None


@dataclass
class AnalysisResult:
    summary: str
    country: str
    event_type: str
    risk_level: str
    risk_score: int
    confidence: int
    affected_regions: List[str] = field(default_factory=list)
    affected_shipping_routes: List[str] = field(default_factory=list)
    affected_suppliers: List[str] = field(default_factory=list)
    possible_market_impact: str = ""
    short_term_prediction: str = ""
    long_term_prediction: str = ""
    reasoning: str = ""
