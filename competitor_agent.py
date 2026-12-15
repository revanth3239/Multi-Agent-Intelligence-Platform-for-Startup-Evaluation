"""
agents/competitor_agent.py – Rates the competitive intensity.

Sources of competitor data (R3.11):
  1. The startup's own `competitors` field (comma-separated names).
  2. Other startups in the same industry from the database (passed via world_state).

Scoring (deterministic):
  Start at 80 (assume low competition).
  -10 per named competitor (capped at -40).
  -10 per same-industry startup in the DB (capped at -20).
  Result: higher score = less competition = better.
"""
from agents.base_agent import BaseAgent


def _label(score: int) -> str:
    if score >= 70:
        return "Low Competition"
    if score >= 45:
        return "Medium Competition"
    return "High Competition"


class CompetitorAnalysisAgent(BaseAgent):
    name = "Competitor Analysis"

    def analyze(self, startup: dict, world_state: dict) -> dict:
        # Named competitors from the startup record
        competitors_raw = startup.get("competitors") or ""
        named = [c.strip() for c in competitors_raw.split(",") if c.strip()]

        # Same-industry startups from the DB (populated by orchestrator)
        peer_startups = world_state.get("peer_startups", [])

        score = 80
        score -= min(len(named) * 10, 40)
        score -= min(len(peer_startups) * 10, 20)
        score = max(int(round(score)), 0)
        label = _label(score)

        named_str = ", ".join(named) if named else "none listed"
        peer_str  = str(len(peer_startups)) if peer_startups else "none"

        fallback = (
            f"{startup.get('name')} faces {len(named)} named competitors ({named_str}) "
            f"and {len(peer_startups)} peers in the {startup.get('industry')} space. "
            f"Competitive intensity score: {score}/100 ({label})."
        )
        prompt = (
            f"You are a competitive analyst. In exactly 3 sentences, evaluate the competitive "
            f"landscape for {startup.get('name')}, a {startup.get('industry')} startup. "
            f"Key competitors: {named_str}. There are {peer_str} similar-stage companies in the DB. "
            f"Focus on market positioning and differentiation potential."
        )
        summary = self.get_summary(prompt, fallback)

        result = {
            "agent": self.name,
            "score": score,
            "label": label,
            "summary": summary,
            "details": {
                "named_competitors": named,
                "peer_count": len(peer_startups),
            }
        }
        world_state["competitor_analysis"] = result
        return result
