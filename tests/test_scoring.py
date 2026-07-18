from app.services.scoring_service import (
    build_executive_alert,
    build_explanation_bullets,
    build_predictions,
    generate_seriousness_score,
)


def test_generate_seriousness_score_combines_factors():
    article = {
        "title": "US sanctions and Strait of Hormuz incident raise oil supply concerns",
        "description": "Military tensions disrupt shipping routes near Hormuz.",
    }

    result = generate_seriousness_score(article)

    assert result["seriousness_score"] >= 80
    assert result["confidence_score"] >= 70
    assert result["reason"]


def test_build_executive_alert_and_bullets():
    alert = build_executive_alert(94, "Iran", "Strait of Hormuz")
    bullets = build_explanation_bullets(94, "Iran", "Strait of Hormuz")

    assert "High Risk" in alert
    assert len(bullets) == 3
    assert all(bullets)


def test_build_predictions_boost_india_risk_for_hormuz_news():
    analysis = {
        "risk_score": 82,
        "country": "Iran",
        "affected_shipping_routes": ["Strait of Hormuz"],
    }
    seriousness = {"seriousness_score": 88, "confidence_score": 90, "reason": "sanctions"}

    result = build_predictions(analysis, seriousness, article_text="India crude import concern near Hormuz")

    assert result["india_import_risk"] >= 85
    assert result["supply_disruption_probability"] >= 80
