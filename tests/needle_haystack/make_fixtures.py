"""Generates 3 needle-in-a-haystack fixture notes for KR2: a unique fact is
buried at a different relative position (start/middle/end) in each note, with
enough irrelevant filler around it to genuinely stress retrieval rather than
just testing whether the file as a whole gets pulled in.
"""

from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent / "fixture_vault"

_FILLER_TEMPLATES = [
    "Many people who get into {topic} start by reading a few beginner guides before "
    "settling into their own routine.",
    "One common mistake in {topic} is rushing early steps instead of building a "
    "solid foundation first.",
    "There's an ongoing debate among {topic} enthusiasts about which approach "
    "yields the most consistent results.",
    "A useful habit is keeping a running log of what worked and what didn't when "
    "practicing {topic}.",
    "Seasonal changes can affect how people approach {topic}, since conditions "
    "rarely stay the same year-round.",
    "Budget is often the deciding factor in how deep someone goes into {topic} "
    "as a hobby versus a casual interest.",
    "Online communities dedicated to {topic} tend to share a lot of conflicting "
    "advice, so it pays to test things yourself.",
    "Most guides on {topic} recommend starting small and scaling up once the "
    "basics feel comfortable.",
]

CASES = [
    {
        "file": "gardening_notes.md",
        "topic": "urban gardening",
        "needle_position": "start",
        "n_sections": 8,
        "paragraphs_per_section": 5,
        "needle_line": (
            "The reset code for the smart irrigation controller is BLUEBELL-7742."
        ),
        "question": "What is the reset code for the smart irrigation controller?",
        "needle_fact": "BLUEBELL-7742",
    },
    {
        "file": "recipe_notes.md",
        "topic": "slow-cooker recipes",
        "needle_position": "middle",
        "n_sections": 10,
        "paragraphs_per_section": 6,
        "needle_line": (
            "Aunt Carol's secret ingredient in her chili is two tablespoons of "
            "ground cardamom."
        ),
        "question": "What is Aunt Carol's secret ingredient in her chili?",
        "needle_fact": "cardamom",
    },
    {
        "file": "renovation_notes.md",
        "topic": "home renovation",
        "needle_position": "end",
        "n_sections": 12,
        "paragraphs_per_section": 5,
        "needle_line": (
            "The contractor's license number for the kitchen remodel is CA-994417."
        ),
        "question": "What is the contractor's license number for the kitchen remodel?",
        "needle_fact": "CA-994417",
    },
]


def _filler_paragraph(topic: str, section: int, para: int) -> str:
    template = _FILLER_TEMPLATES[(section * 7 + para * 3) % len(_FILLER_TEMPLATES)]
    return f"({section}.{para}) {template.format(topic=topic)}"


def _section_index_for_position(position: str, n_sections: int) -> int:
    if position == "start":
        return 0
    if position == "middle":
        return n_sections // 2
    if position == "end":
        return n_sections - 1
    raise ValueError(f"unknown position: {position}")


def _build_content(case: dict) -> str:
    topic = case["topic"]
    n_sections = case["n_sections"]
    paragraphs_per_section = case["paragraphs_per_section"]
    needle_section = _section_index_for_position(case["needle_position"], n_sections)

    lines = [f"# {topic.title()}", ""]
    for s in range(n_sections):
        lines.append(f"## Section {s + 1}: {topic.title()} notes part {s + 1}")
        lines.append("")
        for p in range(paragraphs_per_section):
            lines.append(_filler_paragraph(topic, s, p))
            lines.append("")
            if s == needle_section and p == paragraphs_per_section // 2:
                lines.append(case["needle_line"])
                lines.append("")
    return "\n".join(lines)


def build_fixture_vault() -> None:
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        content = _build_content(case)
        (FIXTURE_DIR / case["file"]).write_text(content)


if __name__ == "__main__":
    build_fixture_vault()
    print(f"Wrote {len(CASES)} fixture file(s) to {FIXTURE_DIR}")
