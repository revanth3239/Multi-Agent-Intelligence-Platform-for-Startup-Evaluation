"""
agents/market_agent.py – Analyses market size and industry growth outlook.

Scoring is taken directly from market_data.py (deterministic lookup).
The agent also adjusts slightly based on the startup's growth relative to the market.
"""
from agents.base_agent import BaseAgent
from agents.market_data import get_market_data


def _label(score: int) -> str:
    if score >= 80:
        return "High Growth"
    if score >= 60:
        return "Stable"
    return "Declining"


class MarketAnalysisAgent(BaseAgent):
    name = "Market Analysis"

    def analyze(self, startup: dict, world_state: dict) -> dict:
        industry = startup.get("industry") or ""
        market   = get_market_data(industry)

        base_score  = market["score"]
        growth_rate = float(startup.get("growth_rate") or 0)

        # Bonus/penalty: startup growing faster than market → up to +5 pts
        market_growth = market["growth_pct"]
        if growth_rate > market_growth * 1.5:
            base_score = min(base_score + 5, 100)
        elif growth_rate < market_growth * 0.5 and growth_rate > 0:
            base_score = max(base_score - 5, 0)

        score = int(round(base_score))
        label = _label(score)

        fallback = (
            f"The {industry} market has an estimated {market['growth_pct']}% annual growth rate. "
            f"{market['outlook']} "
            f"Market attractiveness score: {score}/100 ({label})."
        )
        prompt = (
            f"You are a market analyst. In exactly 3 sentences, assess the market opportunity "
            f"for a {industry} startup, given the industry grows at ~{market['growth_pct']}% annually. "
            f"{market['outlook']} Be factual and brief."
        )
        summary = self.get_summary(prompt, fallback)

        result = {
            "agent": self.name,
            "score": score,
            "label": label,
            "summary": summary,
            "details": {
                "industry": industry,
                "market_growth_pct": market["growth_pct"],
                "market_outlook": market["outlook"],
            }
        }
        world_state["market_analysis"] = result
        return result
