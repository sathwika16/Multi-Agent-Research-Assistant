from __future__ import annotations

from ..llm import llm
from ..models import AgentState


class CriticAgent:
    name = "critic"

    def run(self, state: AgentState) -> AgentState:
        findings_text = "\n".join(
            [
                f"Use case: {f.use_case}; Approach: {f.implementation_approach}; Impact: {f.expected_impact}; Risks: {f.risks}; Maturity: {f.maturity_level}"
                for f in state.findings
            ]
        )

        system_prompt = (
            "You are a strict reviewer. Identify weaknesses in evidence grounding, overlap between use cases, "
            "and missing risk controls. Keep it concise."
        )
        user_prompt = (
            "Review this draft and provide critique with 3 sections: gaps, risk-of-hallucination, improvements.\n"
            f"{findings_text}"
        )

        state.critique = llm.complete(system_prompt, user_prompt)
        if state.critique.lower().startswith("mock mode active"):
            state.critique = self._deterministic_critique(state)
        state.revision_notes = "Applied critique loop: tighten evidence and de-duplicate overlapping use cases."
        return state

    def _deterministic_critique(self, state: AgentState) -> str:
        gaps = []
        hallucination_risks = []
        improvements = []

        if any("limited direct evidence match" in " ".join(f.evidence).lower() for f in state.findings):
            gaps.append("Some use cases rely on weak evidence matches and need manual source validation.")

        if any(len(f.evidence) < 2 for f in state.findings):
            gaps.append("A few use cases have sparse citations; evidence depth should be increased.")

        hallucination_risks.append("Impact estimates are directional and should not be treated as guaranteed outcomes.")
        hallucination_risks.append("Public web snippets can be noisy; rely on trusted domain filtering and human review.")

        improvements.append("Add domain allow-listing and remove low-signal sources before final submission.")
        improvements.append("Add per-use-case confidence score based on citation count and source quality.")
        improvements.append("Include at least one enterprise or analyst report citation per use case.")

        return (
            "gaps:\n- "
            + "\n- ".join(gaps if gaps else ["No major structural gaps found."])
            + "\n\nrisk-of-hallucination:\n- "
            + "\n- ".join(hallucination_risks)
            + "\n\nimprovements:\n- "
            + "\n- ".join(improvements)
        )


critic_agent = CriticAgent()
