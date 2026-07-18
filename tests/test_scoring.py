from app.services.scoring_service import (
    generate_seriousness_score,
    build_executive_alert,
    build_explanation_bullets,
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
