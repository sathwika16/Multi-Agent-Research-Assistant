from __future__ import annotations

from .models import Finding


def _score_non_empty(text: str) -> int:
    return 5 if text and len(text.strip()) >= 25 else 3 if text.strip() else 1


def compute_self_evaluation(findings: list[Finding]) -> dict:
    if not findings:
        return {
            "scores": {
                "relevance": 1,
                "specificity": 1,
                "risk_completeness": 1,
                "citation_quality": 1,
                "distinctness": 1,
            },
            "overall_score": 1.0,
            "notes": "No findings produced.",
        }

    use_case_names = [f.use_case.lower().strip() for f in findings if f.use_case.strip()]
    distinctness_ratio = len(set(use_case_names)) / max(len(use_case_names), 1)

    relevance = 4
    specificity = round(sum(_score_non_empty(f.implementation_approach) for f in findings) / len(findings))
    risk_completeness = round(sum(_score_non_empty(f.risks) for f in findings) / len(findings))
    citation_quality = round(
        sum(5 if f.evidence and len(f.evidence) >= 1 else 2 for f in findings) / len(findings)
    )
    distinctness = 5 if distinctness_ratio >= 0.9 else 3

    scores = {
        "relevance": relevance,
        "specificity": int(specificity),
        "risk_completeness": int(risk_completeness),
        "citation_quality": int(citation_quality),
        "distinctness": distinctness,
    }

    overall = round(sum(scores.values()) / len(scores), 2)

    notes = (
        "Heuristic self-evaluation computed from output structure. "
        "Treat as internal quality signal, not external ground truth."
    )

    return {"scores": scores, "overall_score": overall, "notes": notes}
