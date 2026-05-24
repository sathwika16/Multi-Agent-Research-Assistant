# GCPL AI Hackathon - Option A Multi-Agent Research Assistant

This project implements a multi-agent system to research and produce a structured report for:

> Identify the top 5 emerging GenAI use cases in FMCG supply chains. For each use case, describe implementation approach, expected impact, risks, and maturity level.

## Why this matches the brief

- Multi-agent workflow with explicit roles: `planner`, `researcher`, `analyst`, `critic`
- Tool usage: web search (`duckduckgo-search`)
- Structured output: `outputs/report.json` and `outputs/report.md`
- Reflection loop: critic reviews draft and logs revision notes
- Documented architecture and trade-offs in `docs/`

## Project structure

```text
src/
  agents/
    planner.py
    researcher.py
    analyst.py
    critic.py
  tools/
    search.py
  config.py
  llm.py
  models.py
  orchestrator.py
  reporting.py
  main.py
scripts/
  run_demo.ps1
docs/
  architecture.md
  evaluation.md
  slides.md
  demo_script.md
  submission_checklist.md
requirements.txt
.env.example
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Optional: set OPENAI_API_KEY in .env for real LLM output
python -m src.main
```

Outputs are generated in `outputs/`.

## Submission support docs

- Slide content draft: `docs/slides.md`
- Demo narration script: `docs/demo_script.md`
- Final handoff checklist: `docs/submission_checklist.md`

## Demo walkthrough script (5-10 min)

1. Explain the problem statement and agent roles.
2. Show code modules and orchestration flow.
3. Run `python -m src.main`.
4. Open `outputs/report.md` and `outputs/report.json`.
5. Show critique loop output.
6. Demonstrate edge case by disabling internet and rerunning (search fallback handling).

## Technology choices and reasoning

- **Python**: rapid prototyping and strong AI ecosystem.
- **OpenAI API (optional) + mock fallback**: supports full capability while still allowing offline execution.
- **DuckDuckGo search**: simple, no-key retrieval tool for quick evidence gathering.
- **Dataclass state object**: lightweight orchestration state across agents.

## Known limitations

- Search snippets are shallow proxies for full document retrieval.
- No persistent long-term memory layer across runs.
- Citation quality depends on search result quality.
- Evaluation is currently qualitative; can be expanded with scoring rubrics.
