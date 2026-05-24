from __future__ import annotations

from ..models import AgentState
from ..tools.search import search_tool


class ResearcherAgent:
    name = "researcher"

    def run(self, state: AgentState) -> AgentState:
        candidate_queries = [
            "GenAI FMCG supply chain demand forecasting case study",
            "Generative AI procurement contract analysis FMCG",
            "AI warehouse operations copilots consumer goods",
            "GenAI supplier risk monitoring retail supply chain",
            "LLM logistics route optimization consumer packaged goods",
            "AI quality inspection vision models FMCG manufacturing",
            "Generative AI trade promotion optimization FMCG",
        ]

        for query in candidate_queries:
            state.research_notes[query] = search_tool.search(query)

        return state


researcher_agent = ResearcherAgent()
