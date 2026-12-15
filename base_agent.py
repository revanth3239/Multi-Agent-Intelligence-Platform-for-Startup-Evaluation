"""
agents/base_agent.py – Abstract base class for all analysis agents.

Every agent must:
  - subclass BaseAgent
  - override analyze(startup, world_state) -> dict
  - call self.get_summary(prompt, fallback) instead of calling the LLM directly

The LLM is used only for the summary text; all scoring is deterministic.
"""
import threading


class BaseAgent:
    """Base class that handles LLM summary generation with a timeout fallback."""

    name = "Base Agent"

    def __init__(self, llm=None):
        self.llm = llm  # callable(prompt) -> str, or None

    # ------------------------------------------------------------------
    # To be implemented by subclasses
    # ------------------------------------------------------------------

    def analyze(self, startup: dict, world_state: dict) -> dict:
        raise NotImplementedError(f"{self.name}.analyze() is not implemented")

    # ------------------------------------------------------------------
    # LLM summary with timeout and fallback
    # ------------------------------------------------------------------

    def get_summary(self, prompt: str, fallback: str) -> str:
        """
        Try the LLM with a 10-second timeout.
        Return fallback if LLM is unavailable, times out, or raises.
        """
        if self.llm is None:
            return fallback

        result = [fallback]  # mutable container for thread

        def call_llm():
            try:
                result[0] = self.llm(prompt)
            except Exception:
                pass  # keep fallback

        thread = threading.Thread(target=call_llm, daemon=True)
        thread.start()
        thread.join(timeout=10)
        return result[0]
