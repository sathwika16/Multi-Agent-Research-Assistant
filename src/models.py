from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Finding:
    use_case: str
    implementation_approach: str
    expected_impact: str
    risks: str
    maturity_level: str
    evidence: list[str] = field(default_factory=list)


@dataclass
class AgentState:
    topic: str
    plan: list[str] = field(default_factory=list)
    research_notes: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    critique: str = ""
    revision_notes: str = ""
    self_evaluation: dict[str, Any] = field(default_factory=dict)
