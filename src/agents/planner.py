from __future__ import annotations

from ..models import AgentState


class PlannerAgent:
    name = "planner"

    def run(self, state: AgentState) -> AgentState:
        state.plan = [
            "List candidate GenAI FMCG supply-chain use cases.",
            "Collect evidence from web sources for each candidate.",
            "Score candidates by impact, feasibility, and maturity.",
            "Draft a structured top-5 report.",
            "Run critique and revise weak sections.",
        ]
        return state


planner_agent = PlannerAgent()
