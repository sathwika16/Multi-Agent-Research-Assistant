from __future__ import annotations

REPORT_SCHEMA: dict = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "FMCG GenAI Use Case Report",
    "type": "object",
    "required": ["topic", "plan", "findings", "critique", "revision_notes", "self_evaluation"],
    "properties": {
        "topic": {"type": "string"},
        "plan": {"type": "array", "items": {"type": "string"}},
        "findings": {
            "type": "array",
            "minItems": 5,
            "maxItems": 5,
            "items": {
                "type": "object",
                "required": [
                    "use_case",
                    "implementation_approach",
                    "expected_impact",
                    "risks",
                    "maturity_level",
                    "evidence",
                ],
                "properties": {
                    "use_case": {"type": "string"},
                    "implementation_approach": {"type": "string"},
                    "expected_impact": {"type": "string"},
                    "risks": {"type": "string"},
                    "maturity_level": {"type": "string"},
                    "evidence": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        "critique": {"type": "string"},
        "revision_notes": {"type": "string"},
        "self_evaluation": {
            "type": "object",
            "required": ["scores", "overall_score", "notes"],
            "properties": {
                "scores": {"type": "object"},
                "overall_score": {"type": "number"},
                "notes": {"type": "string"},
            },
        },
    },
}
