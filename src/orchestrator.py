from __future__ import annotations

from .agents.analyst import analyst_agent
from .agents.critic import critic_agent
from .agents.planner import planner_agent
from .agents.researcher import researcher_agent
from .models import AgentState


class MultiAgentResearchAssistant:
    def run(self, topic: str) -> AgentState:
        state = AgentState(topic=topic)

        state = planner_agent.run(state)
        state = researcher_agent.run(state)
        state = analyst_agent.run(state)
        state = critic_agent.run(state)

        return state


assistant = MultiAgentResearchAssistant()
