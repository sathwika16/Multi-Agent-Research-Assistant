from __future__ import annotations

from .models import Finding


def apply_output_guardrails(findings: list[Finding]) -> list[Finding]:
    cleaned: list[Finding] = []
    seen: set[str] = set()

    for finding in findings:
        key = finding.use_case.strip().lower()
        if not key or key in seen:
            continue

        if not finding.risks.strip():
            finding.risks = "Risk not provided by model; requires analyst review."

        if not finding.evidence:
            finding.evidence = [
                "No evidence extracted. Marked for manual verification to reduce hallucination risk."
            ]

        finding.expected_impact = finding.expected_impact.replace("guaranteed", "expected")

        seen.add(key)
        cleaned.append(finding)

        if len(cleaned) == 5:
            break

    return cleaned
