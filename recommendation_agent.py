"""
agents/recommendation_agent.py – Final investment recommendation (R3.7).

Overall score formula:
  0.30 × startup_score
  + 0.25 × market_score
  + 0.20 × competitor_score
  + 0.25 × (100 − risk_score)

Recommendation:
  ≥ 80  → Invest
  60–79 → Monitor
  < 60  → Avoid
"""
from agents.base_agent import BaseAgent


def _recommendation(score: int) -> str:
    if score >= 80:
        return "Invest"
    if score >= 60:
        return "Monitor"
    return "Avoid"


class RecommendationAgent(BaseAgent):
    name = "Recommendation"

    def analyze(self, startup: dict, world_state: dict) -> dict:
        s = world_state.get("startup_evaluation", {}).get("score", 50)
        m = world_state.get("market_analysis",   {}).get("score", 50)
        c = world_state.get("competitor_analysis",{}).get("score", 50)
        r = world_state.get("risk_assessment",    {}).get("score", 50)

        overall = int(round(0.30 * s + 0.25 * m + 0.20 * c + 0.25 * (100 - r)))
        recommendation = _recommendation(overall)

        fallback = (
            f"Based on startup score {s}, market score {m}, "
            f"competitor score {c} and risk index {r}, "
            f"the weighted overall score is {overall}/100. "
            f"Recommendation: {recommendation}."
        )
        prompt = (
            f"You are an investment committee advisor. In exactly 3 sentences, justify a "
            f"'{recommendation}' recommendation for {startup.get('name')} "
            f"(overall score {overall}/100, startup {s}, market {m}, competition {c}, risk {r}). "
            f"Be direct and reference the numbers."
        )
        summary = self.get_summary(prompt, fallback)

        result = {
            "agent": self.name,
            "score": overall,
            "label": recommendation,
            "summary": summary,
            "details": {
                "startup_score": s,
                "market_score": m,
                "competitor_score": c,
                "risk_score": r,
                "formula": f"0.30×{s} + 0.25×{m} + 0.20×{c} + 0.25×{100-r} = {overall}",
            }
        }

        # Write final values to world_state for the orchestrator
        world_state["recommendation"] = {
            "overall_score": overall,
            "risk_level": world_state.get("risk_assessment", {}).get("label", "Medium"),
            "recommendation": recommendation,
            "summary": summary,
        }
        return result
