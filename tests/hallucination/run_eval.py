"""KR1 verification: runs the fixed question set against the real vault and
prints each answer with its citations for manual faithfulness review.

Hallucination rate isn't auto-scored here — per the product brief, each claim
in each answer must be manually checked against the cited note excerpts.
Target: < 10% (at most 1 of 10 questions may contain a fabricated claim).
"""

import asyncio
import json
from pathlib import Path

from agent.query_agent import ask

QUESTIONS_FILE = Path(__file__).resolve().parent / "questions.json"


def main() -> None:
    cases = json.loads(QUESTIONS_FILE.read_text())

    if any(c["question"].startswith("TODO") for c in cases):
        print(
            "Warning: questions.json still has TODO placeholders — replace all "
            "10 with real questions about your vault before scoring KR1.\n"
        )

    for i, case in enumerate(cases, 1):
        result = asyncio.run(ask(case["question"]))
        print(f"=== Q{i} [{case.get('category', '?')}]: {case['question']}")
        print(f"--- Answer:\n{result.answer}\n")
        if result.citations:
            print("--- Citations:")
            for c in result.citations:
                print(f"  [{c.file}] {c.snippet[:120]}")
        else:
            print("--- Citations: (none — check this is an expected 'not in notes' case)")
        print()

    print(
        f"Reviewed {len(cases)} question(s). Manually check every claim in each answer "
        "against its cited excerpts. KR1 target: hallucination rate < 10%."
    )


if __name__ == "__main__":
    main()
