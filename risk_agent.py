"""
agents/risk_agent.py – Aggregates risk signals from earlier agents (R3.6).

Reads startup_evaluation, market_analysis and competitor_analysis from world_state.

Risk score (0-100, where 100 = maximum risk):
  Base: 50
  -10  if startup score ≥ 80 (strong fundamentals reduce risk)
  -10  if market score ≥ 80 (buoyant market reduces risk)
  +15  if competitor score < 45 (fierce competition raises risk)
  +10  if funding is 0 or very low (< 500 k)
  +10  if growth_rate < 5 (low traction)
  -10  if stage is Series B or C (later stages de-risk)

Risk level:
  0-39  → Low
  40-69 → Medium
  70+   → High
"""
from agents.base_agent import BaseAgent


def _risk_level(risk_score: int) -> str:
    if risk_score < 40:
        return "Low"
    if risk_score < 70:
        return "Medium"
    return "High"


class RiskAssessmentAgent(BaseAgent):
    name = "Risk Assessment"

    def analyze(self, startup: dict, world_state: dict) -> dict:
        startup_eval  = world_state.get("startup_evaluation", {})
        market_res    = world_state.get("market_analysis", {})
        competitor_res = world_state.get("competitor_analysis", {})

        risk = 50

        s_score = startup_eval.get("score", 50)
        m_score = market_res.get("score", 50)
        c_score = competitor_res.get("score", 50)

        if s_score >= 80:
            risk -= 10
        if m_score >= 80:
            risk -= 10
        if c_score < 45:
            risk += 15

        funding = float(startup.get("funding") or 0)
        if funding < 500_000:
            risk += 10

        growth = float(startup.get("growth_rate") or 0)
        if growth < 5:
            risk += 10

        stage = startup.get("stage") or ""
        if stage in ("Series B", "Series C"):
            risk -= 10

        risk = int(max(0, min(100, round(risk))))
        level = _risk_level(risk)

        # For final recommendation the agent exposes score = risk (high risk = high number).
        # The recommendation agent uses (100 - risk_score) so the formula stays consistent.
        fallback = (
            f"Risk assessment based on startup fundamentals (score {s_score}), "
            f"market outlook (score {m_score}), and competition (score {c_score}). "
            f"Overall risk: {level} (risk index {risk}/100)."
        )
        prompt = (
            f"You are a risk analyst. In exactly 3 sentences, assess the investment risk for "
            f"{startup.get('name')}, given: startup score {s_score}/100, market score {m_score}/100, "
            f"competitor score {c_score}/100, {growth:.0f}% growth rate and {stage} stage. "
            f"Identify the top risk factors concisely."
        )
        summary = self.get_summary(prompt, fallback)

        result = {
            "agent": self.name,
            "score": risk,
            "label": level,
            "summary": summary,
            "details": {
                "risk_index": risk,
                "startup_score_used": s_score,
                "market_score_used": m_score,
                "competitor_score_used": c_score,
            }
        }
        world_state["risk_assessment"] = result
        return result
