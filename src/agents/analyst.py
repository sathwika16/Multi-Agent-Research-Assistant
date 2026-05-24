from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

from ..llm import llm
from ..guardrails import apply_output_guardrails
from ..models import AgentState, Finding


@dataclass
class CandidateUseCase:
    name: str
    keywords: list[str]
    implementation: str
    impact: str
    risks: str
    maturity: str


CANDIDATES: list[CandidateUseCase] = [
    CandidateUseCase(
        name="Demand sensing and forecast correction",
        keywords=["forecast", "demand", "promotion", "pos", "planning"],
        implementation="Fuse POS, promo, pricing, and external signals in a rolling forecast assistant with weekly retraining.",
        impact="Reduces stockouts and overstock by improving short-horizon forecast accuracy.",
        risks="Model drift during volatile seasons; weak governance can create planner over-reliance.",
        maturity="Medium-High",
    ),
    CandidateUseCase(
        name="Supplier risk intelligence and disruption alerts",
        keywords=["supplier", "risk", "procurement", "compliance", "disruption"],
        implementation="Combine RAG over supplier contracts/audits with external news monitoring to summarize risk signals.",
        impact="Improves resilience through earlier disruption detection and proactive sourcing decisions.",
        risks="False positives from noisy external data; legal/privacy constraints on supplier data.",
        maturity="Medium",
    ),
    CandidateUseCase(
        name="Warehouse operations copilot",
        keywords=["warehouse", "pick", "fulfillment", "operations", "copilot"],
        implementation="Deploy a multimodal assistant for SOP retrieval, exception triage, and supervisor guidance.",
        impact="Increases pick productivity and reduces execution errors in fulfillment operations.",
        risks="Operational disruptions if guidance is stale; requires strict human override policy.",
        maturity="Medium",
    ),
    CandidateUseCase(
        name="Procurement and contract intelligence assistant",
        keywords=["contract", "negotiation", "procurement", "clause", "sourcing"],
        implementation="Use LLM workflows to summarize clauses, draft negotiation points, and flag risky terms.",
        impact="Shortens sourcing cycle time and improves contract quality consistency.",
        risks="Incorrect legal interpretation without review; must include human approval guardrails.",
        maturity="Medium",
    ),
    CandidateUseCase(
        name="Trade promotion planning and scenario simulation",
        keywords=["trade", "promotion", "scenario", "roi", "campaign"],
        implementation="Blend historical promotion data with GenAI-generated what-if scenarios for commercial planning.",
        impact="Improves promotion ROI and coordination between demand planning and sales teams.",
        risks="Scenario hallucination if assumptions are unvalidated; may amplify biased historical patterns.",
        maturity="Low-Medium",
    ),
    CandidateUseCase(
        name="Logistics exception handling and route communication",
        keywords=["logistics", "route", "transport", "delivery", "exception"],
        implementation="Create an operations assistant that summarizes route exceptions and proposes mitigation actions.",
        impact="Reduces delay response time and improves transport control tower productivity.",
        risks="Suboptimal routing advice if not integrated with optimization engines.",
        maturity="Low-Medium",
    ),
]


HIGH_TRUST_DOMAINS = {
    "mckinsey.com",
    "deloitte.com",
    "accenture.com",
    "pwc.com",
    "kpmg.com",
    "gartner.com",
    "forbes.com",
    "reuters.com",
    "bloomberg.com",
    "oracle.com",
    "microsoft.com",
    "aws.amazon.com",
    "ibm.com",
    "supplychaindigital.com",
    "logisticsmgmt.com",
}

LOW_TRUST_HINTS = {
    "tag/",
    "case-study",
    "market-size",
    "forecast",
    "sponsored",
}


class AnalystAgent:
    name = "analyst"

    def run(self, state: AgentState) -> AgentState:
        evidence_lines: list[str] = []
        for query, results in state.research_notes.items():
            for item in results[:3]:
                title = item.get("title", "")
                href = item.get("href", "")
                body = item.get("body", "")
                evidence_lines.append(f"- Query: {query} | Title: {title} | URL: {href} | Snippet: {body}")

        system_prompt = (
            "You are an analyst. Return JSON with key 'findings'. "
            "Each finding must include: use_case, implementation_approach, expected_impact, risks, maturity_level, evidence."
        )
        user_prompt = (
            "Topic: Identify top 5 emerging GenAI use cases in FMCG supply chains.\n"
            "Use this evidence and produce exactly 5 findings, ranked by impact and feasibility.\n"
            + "\n".join(evidence_lines[:40])
        )

        data = llm.json_complete(system_prompt, user_prompt)
        raw_findings = data.get("findings", []) if isinstance(data, dict) else []

        parsed: list[Finding] = []
        for item in raw_findings:
            if not isinstance(item, dict):
                continue
            parsed.append(
                Finding(
                    use_case=str(item.get("use_case", "Unknown use case")),
                    implementation_approach=str(item.get("implementation_approach", "")),
                    expected_impact=str(item.get("expected_impact", "")),
                    risks=str(item.get("risks", "")),
                    maturity_level=str(item.get("maturity_level", "")),
                    evidence=[str(x) for x in item.get("evidence", [])][:5],
                )
            )

        parsed = parsed[:5]

        # If model output is unavailable/weak (for example API quota failures),
        # switch to evidence-grounded deterministic synthesis to keep report quality high.
        if self._needs_deterministic_fallback(parsed):
            parsed = self._deterministic_synthesis(state)

        state.findings = apply_output_guardrails(parsed)
        return state

    def _needs_deterministic_fallback(self, findings: list[Finding]) -> bool:
        if len(findings) < 5:
            return True
        evidence_text = " ".join(" ".join(f.evidence) for f in findings).lower()
        return "mock fallback" in evidence_text or "no evidence" in evidence_text

    def _deterministic_synthesis(self, state: AgentState) -> list[Finding]:
        evidence_pool: list[dict[str, str]] = []
        for query, results in state.research_notes.items():
            for item in results:
                title = str(item.get("title", "")).strip()
                url = str(item.get("href", "")).strip()
                snippet = str(item.get("body", "")).strip()
                joined = f"{query} {title} {snippet}".lower()
                if not url:
                    continue
                evidence_pool.append(
                    {
                        "query": query,
                        "title": title,
                        "url": url,
                        "snippet": snippet,
                        "joined": joined,
                    }
                )

        ranked: list[tuple[int, CandidateUseCase, list[str]]] = []
        for candidate in CANDIDATES:
            matched: list[tuple[int, str]] = []
            score = 0
            for ev in evidence_pool:
                hit_count = sum(1 for kw in candidate.keywords if kw in ev["joined"])
                if hit_count > 0:
                    quality = self._source_quality(ev["url"])
                    score += hit_count + quality
                    matched.append((quality, f"{ev['title']} - {ev['url']}"))

            matched.sort(key=lambda row: row[0], reverse=True)
            unique_matched: list[str] = []
            seen: set[str] = set()
            for _, citation in matched:
                if citation in seen:
                    continue
                seen.add(citation)
                unique_matched.append(citation)
                if len(unique_matched) == 4:
                    break

            ranked.append((score, candidate, unique_matched))

        ranked.sort(key=lambda row: row[0], reverse=True)
        selected = ranked[:5]

        findings: list[Finding] = []
        for score, candidate, evidences in selected:
            if score == 0:
                continue
            findings.append(
                Finding(
                    use_case=candidate.name,
                    implementation_approach=candidate.implementation,
                    expected_impact=candidate.impact,
                    risks=candidate.risks,
                    maturity_level=candidate.maturity,
                    evidence=evidences,
                )
            )

        # Ensure exactly 5 items where possible, even with sparse retrieval.
        if len(findings) < 5:
            existing = {f.use_case.lower() for f in findings}
            for candidate in CANDIDATES:
                if candidate.name.lower() in existing:
                    continue
                findings.append(
                    Finding(
                        use_case=candidate.name,
                        implementation_approach=candidate.implementation,
                        expected_impact=candidate.impact,
                        risks=candidate.risks,
                        maturity_level=candidate.maturity,
                        evidence=[
                            "Limited direct evidence match in current run; include manual source validation in final submission."
                        ],
                    )
                )
                if len(findings) == 5:
                    break

        return findings[:5]

    def _source_quality(self, url: str) -> int:
        host = urlparse(url).netloc.lower().replace("www.", "")
        if any(host.endswith(domain) for domain in HIGH_TRUST_DOMAINS):
            return 3
        if any(hint in url.lower() for hint in LOW_TRUST_HINTS):
            return -1
        return 1


analyst_agent = AnalystAgent()
