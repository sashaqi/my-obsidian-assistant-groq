# Product Definition Brief: Personal Knowledge Assistant (Working Title)

## 1. Core Problem

Hundreds of Markdown notes are scattered across the user's **Obsidian vault** (a local folder of `.md` files on disk). They contain valuable insights, but in their current form they are:
- **Unsearchable in depth** — filename/keyword search finds strings, not ideas or concepts.
- **Disconnected** — related thoughts written months apart, in different files, have no way of surfacing each other.
- **Effectively write-only** — the notes are captured but rarely retrieved, which undermines the point of taking them.

## 2. MVP Scope

**What it is:** A system that indexes a single local folder — the user's Obsidian vault — of Markdown files and lets the user ask complex, natural-language questions about their contents through a web interface, answered via an agentic retrieval process (not a single-shot vector lookup).

**In scope:**
- Local folder ingestion of the Obsidian vault (one vault directory, recursive, `.md` files only)
- An indexing/embedding pipeline that runs on that vault
- An agentic retrieval loop — the system can issue multiple retrieval queries, inspect intermediate results, and decide whether to search again before answering (as opposed to "top-k chunks → stuff into prompt")
- A minimal web UI: ask a question, see an answer, see which source notes it came from
- Answers grounded in and citing the source notes

**Explicitly out of scope for MVP:**
- Multiple vaults/folders, or cloud sync
- Obsidian-specific features beyond plain Markdown parsing (e.g., no special handling of Dataview queries, Excalidraw embeds, or plugin-generated syntax — `[[wikilinks]]` and `#tags` may be parsed as plain text/structure but are not required to be semantically understood in the MVP)
- Write-back to notes, note creation, or editing from the assistant
- Multi-user support, auth, or hosting beyond localhost
- Non-Markdown formats (PDFs, images, web clips)
- Automatic re-indexing on file change (a manual "re-index" action is acceptable)
- Graph visualization of note connections (a stretch goal, not MVP — notably, Obsidian already has a native graph view; this product's value-add is the agentic Q&A, not re-building the graph)

## 3. OKRs

### Objective: Ensure answer accuracy and faithfulness to the source material

This is the objective that matters most for an MVP whose entire value proposition is "trustworthy answers about your own notes." An assistant that sounds confident but fabricates is worse than no assistant.

**KR1 — Hallucination Rate**
On a fixed test set of 10 questions (spanning factual lookup, synthesis-across-notes, and "not in my notes" cases), the rate at which the system asserts a fact not present in or derivable from the source documents is **< 10%** (i.e., no more than 1 of 10 responses may contain a fabricated claim).
- *Measurement:* Manual review — for each answer, check every asserted claim against the cited source note(s). A claim with no supporting text, or supported only by a misread source, counts as a hallucination.
- *Includes:* Correctly declining to answer ("I don't have information on that in your notes") counts as a pass, not a hallucination — the failure mode being measured is invented facts, not admitted gaps.

**KR2 — Retrieval Precision (Needle-in-a-Haystack)**
Construct 3 needle-in-a-haystack test cases: bury a unique, specific fact inside a much larger irrelevant document (or set of documents) within the vault, then ask a question answerable only by retrieving that exact fact. The system must retrieve and correctly use the needle in **100% (3/3)** of cases.
- *Why it's the bar it is:* Unlike the 10% hallucination tolerance, this KR should have zero tolerance — it isolates the retrieval mechanism itself. If the agentic retrieval process can't reliably find a known, specific fact in a controlled test, the core value proposition (surfacing insights the user has forgotten about) doesn't hold.
- *Test design notes:* Vary needle position (start/middle/end of haystack) and haystack size across the 3 cases to catch position bias or context-window truncation issues.

### Suggested addition (flag, not yet included above)
A lightweight third KR under this same Objective could be added later — e.g., **latency** (answers returned within N seconds) or **citation accuracy** (cited note actually contains the claim, checked separately from hallucination rate) — since a system can be faithful but unusably slow, or faithful in content but wrong in attribution.
