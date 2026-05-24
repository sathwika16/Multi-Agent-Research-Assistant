from __future__ import annotations

from pathlib import Path

from .orchestrator import assistant
from .reporting import write_outputs


def main() -> None:
    topic = (
        "Identify the top 5 emerging GenAI use cases in FMCG supply chains. "
        "For each use case, describe implementation approach, expected impact, risks, and maturity level."
    )

    state = assistant.run(topic=topic)
    output_dir = Path("outputs")
    write_outputs(state, output_dir)

    print("Run completed. Outputs written to outputs/report.md and outputs/report.json")


if __name__ == "__main__":
    main()
