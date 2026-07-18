import math
from typing import Any, Dict, List


def generate_seriousness_score(article: dict[str, Any]) -> dict[str, Any]:
    text = f"{article.get('title', '')} {article.get('description', '')}".lower()
    score = 0
    reasons: List[str] = []

    if any(term in text for term in ["war", "conflict", "escalation", "escalating"]):
        score += 30
        reasons.append("war")
    if any(term in text for term in ["attack", "military", "incident", "troops"]):
        score += 25
        reasons.append("military attack")
    if "sanction" in text:
        score += 20
        reasons.append("sanctions")
    if any(term in text for term in ["supply disruption", "supply chain", "supply concerns", "supply"]):
        score += 20
        reasons.append("supply disruption")
    if any(term in text for term in ["shipping", "delay", "route", "tanker", "maritime", "hormuz", "red sea", "bab-el-mandeb"]):
        score += 15
        reasons.append("shipping delay")
    if "opec" in text:
        score += 15
        reasons.append("OPEC decision")
    if any(term in text for term in ["pipeline", "explosion"]):
        score += 25
        reasons.append("pipeline explosion")
    if any(term in text for term in ["warning", "government"]):
        score += 10
        reasons.append("government warning")
    if any(term in text for term in [">5%", "price spike", "spike", "brent", "wti"]):
        score += 15
        reasons.append("price spike")
    if any(term in text for term in ["hormuz", "red sea", "bab-el-mandeb"]):
        score += 10
        reasons.append("strategic chokepoint")
    if "repeated" in text or "again" in text:
        score += 10
        reasons.append("repeated reporting")

    score = min(100, score)
    confidence = min(100, 70 + min(20, len(reasons) * 3))
    return {
        "seriousness_score": score,
        "confidence_score": confidence,
        "reason": ", ".join(reasons) if reasons else "energy-related market signal",
    }


def build_executive_alert(risk_score: int, country: str, route: str) -> str:
    return (
        f"High Risk: Escalating tensions in {route} increase the probability of {country} crude import disruption "
        f"to {risk_score}%. Immediate procurement diversification is recommended."
    )


def build_explanation_bullets(risk_score: int, country: str, route: str) -> List[str]:
    return [
        f"The event affects key energy corridors tied to {country} and {route}.",
        f"The assessed risk level reached {risk_score} due to supply-chain sensitivity and geopolitical escalation.",
        "Immediate monitoring of shipping and refinery exposure is recommended.",
    ]


def build_predictions(analysis: Dict[str, Any], seriousness: Dict[str, Any], article_text: str = "") -> Dict[str, Any]:
    text = (article_text or "").lower()
    base = max(50, min(95, analysis.get("risk_score", 60) + seriousness.get("seriousness_score", 0) // 5))

    if any(term in text for term in ["india", "indian", "hormuz", "red sea", "sanction", "opec", "shipping", "crude", "refinery"]):
        base = min(100, base + 8)

    if any(term in text for term in ["hormuz", "red sea", "bab-el-mandeb", "maritime", "tanker"]):
        base += 3

    if "india" in text:
        base += 4

    return {
        "supply_disruption_probability": min(100, base),
        "oil_price_probability": min(100, base + 3),
        "shipping_delay_probability": min(100, base + 1),
        "india_import_risk": min(100, base + 6),
    }
