"""KR2 verification: 3 needle-in-a-haystack cases must pass 3/3.

Builds an isolated fixture vault + index under tests/needle_haystack/ so this
never touches the user's real vault or persisted index in data/storage.
"""

import asyncio
import unicodedata
from pathlib import Path

import config

# Models sometimes render plain ASCII punctuation (e.g. "-") using
# typographically "nicer" Unicode look-alikes (e.g. U+2011 non-breaking
# hyphen) inside bold/markdown text. Normalize both sides before matching so
# that doesn't register as a false failure.
_DASH_VARIANTS = "‐‑‒–—−"


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for dash in _DASH_VARIANTS:
        text = text.replace(dash, "-")
    return text

FIXTURE_DIR = Path(__file__).resolve().parent / "fixture_vault"
FIXTURE_STORAGE = Path(__file__).resolve().parent / "_storage"

# Point the shared config at the isolated fixture location before importing
# anything that reads config.VAULT_PATH / config.STORAGE_DIR at call time.
config.VAULT_PATH = str(FIXTURE_DIR)
config.STORAGE_DIR = FIXTURE_STORAGE

from indexing.build_index import build_or_refresh_index  # noqa: E402
from agent.query_agent import ask  # noqa: E402
from tests.needle_haystack.make_fixtures import CASES, build_fixture_vault  # noqa: E402


def main() -> None:
    build_fixture_vault()
    FIXTURE_STORAGE.mkdir(parents=True, exist_ok=True)
    build_or_refresh_index()

    passed = 0
    for case in CASES:
        result = asyncio.run(ask(case["question"]))
        found = _normalize(case["needle_fact"]) in _normalize(result.answer)
        status = "PASS" if found else "FAIL"
        print(f"[{status}] ({case['needle_position']}) {case['question']}")
        if not found:
            print(f"  expected to find: {case['needle_fact']!r}")
            print(f"  got answer: {result.answer[:300]}")
        else:
            passed += 1

    print(f"\n{passed}/{len(CASES)} needle-in-haystack cases passed (KR2 target: {len(CASES)}/{len(CASES)})")


if __name__ == "__main__":
    main()
