"""
agents/startup_agent.py – Evaluates team, traction and product stage.

Scoring (deterministic, 0-100):
  Base:         50
  Growth rate:  up to +20  (capped at 100 % growth → full 20 pts)
  Employees:    +10 if > 50, +5 if 10-50
  Stage bonus:  Pre-Seed 0 | Seed 2 | Series A 8 | Series B 14 | Series C 18
  Revenue:      +10 if revenue > 0, +5 more if revenue > 1 M
  Funding:      +5  if funding > 5 M
Maximum possible: 50+20+10+18+15+5 = 118 → clamped to 100.
"""
from agents.base_agent import BaseAgent

STAGE_BONUS = {
    "Pre-Seed": 0,
    "Seed": 2,
    "Series A": 8,
    "Series B": 14,
    "Series C": 18,
}


def _label(score: int) -> str:
    if score >= 80:
        return "High Potential"
    if score >= 60:
        return "Moderate Potential"
    return "Low Potential"


class StartupEvaluationAgent(BaseAgent):
    name = "Startup Evaluation"

    def analyze(self, startup: dict, world_state: dict) -> dict:
        score = 50

        # Growth rate contribution (0–20 pts)
        growth = float(startup.get("growth_rate") or 0)
        score += min(growth, 100) * 0.20

        # Team size
        employees = int(startup.get("employees") or 0)
        if employees > 50:
            score += 10
        elif employees >= 10:
            score += 5

        # Funding stage
        stage = startup.get("stage") or ""
        score += STAGE_BONUS.get(stage, 0)

        # Revenue
        revenue = float(startup.get("revenue") or 0)
        if revenue > 0:
            score += 10
            if revenue > 1_000_000:
                score += 5

        # Funding amount
        funding = float(startup.get("funding") or 0)
        if funding > 5_000_000:
            score += 5

        score = int(min(round(score), 100))
        label = _label(score)

        fallback = (
            f"{startup.get('name', 'This startup')} is at {stage} stage "
            f"with {employees} employees and {growth:.0f}% growth rate. "
            f"Rule-based evaluation gives a score of {score}/100 ({label})."
        )
        prompt = (
            f"You are a startup analyst. In exactly 3 sentences, evaluate "
            f"{startup.get('name')}, a {startup.get('industry')} startup at "
            f"{stage} stage with {employees} employees, "
            f"${funding/1e6:.1f}M funding and {growth:.0f}% YoY growth. "
            f"Focus on team strength, product maturity and traction signals. "
            f"Be concise and objective."
        )
        summary = self.get_summary(prompt, fallback)

        result = {
            "agent": self.name,
            "score": score,
            "label": label,
            "summary": summary,
            "details": {
                "growth_rate": growth,
                "employees": employees,
                "stage": stage,
                "revenue": revenue,
                "funding": funding,
            }
        }
        world_state["startup_evaluation"] = result
        return result
