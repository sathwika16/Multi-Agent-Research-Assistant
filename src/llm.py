from __future__ import annotations

import json
import time
from typing import Any

from openai import OpenAI

from .config import settings


class LLMClient:
    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.openai_api_key) if settings.use_openai else None

    def complete(self, system_prompt: str, user_prompt: str, *, temperature: float = 0.2) -> str:
        if not self._client:
            return self._mock_response(system_prompt=system_prompt, user_prompt=user_prompt)

        for attempt in range(2):
            try:
                response = self._client.chat.completions.create(
                    model=settings.model_name,
                    temperature=temperature,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                return response.choices[0].message.content or ""
            except Exception as exc:
                if attempt == 0:
                    time.sleep(1)
                    continue
                return self._mock_response(system_prompt=system_prompt, user_prompt=user_prompt, reason=f"OpenAI API error: {exc}")

    def json_complete(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        if not self._client:
            text = self._mock_response(system_prompt=system_prompt, user_prompt=user_prompt)
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return {"raw": text}

        for attempt in range(2):
            try:
                response = self._client.chat.completions.create(
                    model=settings.model_name,
                    temperature=0,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                content = response.choices[0].message.content or "{}"
                return json.loads(content)
            except Exception as exc:
                if attempt == 0:
                    time.sleep(1)
                    continue
                text = self._mock_response(system_prompt=system_prompt, user_prompt=user_prompt, reason=f"OpenAI API error: {exc}")
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return {"raw": text}

    def _mock_response(self, system_prompt: str, user_prompt: str, *, reason: str | None = None) -> str:
        if "json" in system_prompt.lower() or "json" in user_prompt.lower():
            return json.dumps(
                {
                    "findings": [
                        {
                            "use_case": "Demand sensing and forecast correction",
                            "implementation_approach": "Combine POS + promotion + weather signals in a weekly forecasting pipeline.",
                            "expected_impact": "Lower stockouts and excess inventory through faster forecast updates.",
                            "risks": "Data quality drift, overfitting to short-term anomalies.",
                            "maturity_level": "Medium",
                            "evidence": ["Mock fallback output: attach real citations when OPENAI_API_KEY is set."],
                        },
                        {
                            "use_case": "Supplier risk summarization",
                            "implementation_approach": "Use RAG over supplier contracts, compliance reports, and news feeds.",
                            "expected_impact": "Earlier disruption alerts and improved procurement resilience.",
                            "risks": "Hallucinated risk severity if grounding is weak.",
                            "maturity_level": "Medium",
                            "evidence": ["Mock fallback output: attach real citations when OPENAI_API_KEY is set."],
                        },
                        {
                            "use_case": "Warehouse operations copilot",
                            "implementation_approach": "Deploy multimodal assistant for pick-path guidance, SOP retrieval, and exception handling.",
                            "expected_impact": "Higher picking productivity and fewer process deviations.",
                            "risks": "Operational disruption if recommendations conflict with real-time constraints.",
                            "maturity_level": "Medium",
                            "evidence": ["Mock fallback output: attach real citations when OPENAI_API_KEY is set."],
                        },
                        {
                            "use_case": "Procurement negotiation assistant",
                            "implementation_approach": "Use contract-aware LLM workflows to draft negotiation scenarios and summarize clauses.",
                            "expected_impact": "Faster sourcing cycles and improved contract consistency.",
                            "risks": "Legal risk from incorrect clause interpretation.",
                            "maturity_level": "Low-Medium",
                            "evidence": ["Mock fallback output: attach real citations when OPENAI_API_KEY is set."],
                        },
                        {
                            "use_case": "Trade promotion scenario simulation",
                            "implementation_approach": "Combine historical promotion data with GenAI-generated what-if narratives for planners.",
                            "expected_impact": "Improved promotional ROI and reduced demand volatility.",
                            "risks": "False confidence in simulated scenarios without robust validation.",
                            "maturity_level": "Low-Medium",
                            "evidence": ["Mock fallback output: attach real citations when OPENAI_API_KEY is set."],
                        },
                    ]
                }
            )

        prefix = f"Mock mode active ({reason}) " if reason else "Mock mode active because OPENAI_API_KEY is not set. "
        return prefix + "The pipeline still runs for architecture/demo purposes."


llm = LLMClient()
