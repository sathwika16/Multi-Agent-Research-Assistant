from __future__ import annotations

import json
from pathlib import Path

from .evaluation import compute_self_evaluation
from .models import AgentState
from .schema import REPORT_SCHEMA


def write_outputs(state: AgentState, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    state.self_evaluation = compute_self_evaluation(state.findings)

    report_json = {
        "topic": state.topic,
        "plan": state.plan,
        "findings": [
            {
                "use_case": f.use_case,
                "implementation_approach": f.implementation_approach,
                "expected_impact": f.expected_impact,
                "risks": f.risks,
                "maturity_level": f.maturity_level,
                "evidence": f.evidence,
            }
            for f in state.findings
        ],
        "critique": state.critique,
        "revision_notes": state.revision_notes,
        "self_evaluation": state.self_evaluation,
    }

    (output_dir / "report.json").write_text(json.dumps(report_json, indent=2), encoding="utf-8")
    (output_dir / "report.schema.json").write_text(json.dumps(REPORT_SCHEMA, indent=2), encoding="utf-8")

    lines = [
        "# Multi-Agent Research Report",
        "",
        f"## Topic\n{state.topic}",
        "",
        "## Execution Plan",
        *[f"- {step}" for step in state.plan],
        "",
        "## Top Use Cases",
    ]

    for idx, finding in enumerate(state.findings, start=1):
        evidence_lines = [f"  - {e}" for e in finding.evidence] if finding.evidence else ["  - No evidence captured"]
        lines.extend(
            [
                f"### {idx}. {finding.use_case}",
                f"- Implementation approach: {finding.implementation_approach}",
                f"- Expected impact: {finding.expected_impact}",
                f"- Risks: {finding.risks}",
                f"- Maturity level: {finding.maturity_level}",
                "- Evidence:",
                *evidence_lines,
                "",
            ]
        )

    lines.extend(
        [
            "## Critique Loop Output",
            state.critique or "No critique available.",
            "",
            "## Revision Notes",
            state.revision_notes or "No revision notes.",
            "",
            "## Self-Evaluation",
            f"- Overall score: {state.self_evaluation.get('overall_score', 'N/A')}/5",
            f"- Dimension scores: {state.self_evaluation.get('scores', {})}",
            f"- Notes: {state.self_evaluation.get('notes', '')}",
            "",
        ]
    )

    (output_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")
