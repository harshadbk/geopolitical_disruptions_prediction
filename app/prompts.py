ANALYSIS_PROMPT = """
You are an Energy Geopolitical Intelligence Analyst.
Analyze this article.
Return JSON only.
{
  \"summary\": \"\",
  \"country\": \"\",
  \"event_type\": \"\",
  \"risk_level\": \"\",
  \"risk_score\": 0,
  \"confidence\": 0,
  \"affected_regions\": [],
  \"affected_shipping_routes\": [],
  \"affected_suppliers\": [],
  \"possible_market_impact\": \"\",
  \"short_term_prediction\": \"\",
  \"long_term_prediction\": \"\",
  \"reasoning\": \"\"
}
"""
