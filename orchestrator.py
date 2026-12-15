"""
agents/orchestrator.py – Runs all agents in sequence with a shared world_state (R3.5).

Usage:
    orchestrator = Orchestrator(llm=None)
    result = orchestrator.run(startup_dict, peer_startups=[...])
"""
from agents.startup_agent import StartupEvaluationAgent
from agents.market_agent import MarketAnalysisAgent
from agents.competitor_agent import CompetitorAnalysisAgent
from agents.risk_agent import RiskAssessmentAgent
from agents.recommendation_agent import RecommendationAgent


class Orchestrator:
    """
    Runs the five analysis agents in order:
      1. Startup Evaluation
      2. Market Analysis
      3. Competitor Analysis
      4. Risk Assessment       (reads results of 1-3)
      5. Recommendation        (aggregates all)

    Returns a dict with:
      results    – list of per-agent dicts
      final      – {overall_score, risk_level, recommendation, summary}
      log        – list of step strings for the UI / World State Report
    """

    def __init__(self, llm=None):
        self.pipeline = [
            StartupEvaluationAgent(llm),
            MarketAnalysisAgent(llm),
            CompetitorAnalysisAgent(llm),
            RiskAssessmentAgent(llm),
            RecommendationAgent(llm),
        ]

    def run(self, startup: dict, peer_startups: list = None) -> dict:
        """
        Run all agents and return the combined result.

        peer_startups: list of startup dicts with the same industry,
                       excluding the startup being analysed.
        """
        world_state = {
            "startup": startup,
            "peer_startups": peer_startups or [],
            "log": [],
        }

        agent_results = []

        for agent in self.pipeline:
            world_state["log"].append(f"{agent.name} started")
            result = agent.analyze(startup, world_state)
            agent_results.append(result)
            world_state["log"].append(f"{agent.name} completed")

        final = world_state.get("recommendation", {})

        return {
            "results": agent_results,
            "final": final,
            "log": world_state["log"],
            "world_state_snapshot": {
                k: v for k, v in world_state.items()
                if k not in ("startup", "log")
            },
        }
