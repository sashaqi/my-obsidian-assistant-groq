"""Agentic query layer: an LLM agent that can search the vault (possibly
multiple times, with different phrasings) before answering, with every
answer grounded in citations traceable back to source notes.
"""

from dataclasses import dataclass, field

from llama_index.core import Settings, StorageContext, load_index_from_storage
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.query_engine import CitationQueryEngine
from llama_index.core.tools import FunctionTool

import config
from llm_settings import configure_llama_index

SYSTEM_PROMPT = (
    "You answer questions about the user's personal notes (an Obsidian vault). "
    "Always use the search_vault tool to find grounding before answering — never "
    "answer from general knowledge alone. You may call search_vault more than once "
    "with different phrasings if the first search doesn't surface what you need. "
    "If the notes don't contain the answer, say so plainly instead of guessing or "
    "inventing details. Base every claim in your answer strictly on the search "
    "results you were given."
)

_index = None


@dataclass
class Citation:
    file: str
    snippet: str


@dataclass
class AnswerWithCitations:
    answer: str
    citations: list[Citation] = field(default_factory=list)


def _get_index():
    global _index
    if _index is None:
        configure_llama_index()
        storage_context = StorageContext.from_defaults(persist_dir=str(config.STORAGE_DIR))
        _index = load_index_from_storage(storage_context)
    return _index


def _collect_citations(response, citations_out: list[Citation]) -> None:
    for source_node in response.source_nodes:
        meta = source_node.node.metadata
        citation = Citation(
            file=meta.get("file_name", "unknown"),
            snippet=source_node.node.get_content()[:300].strip(),
        )
        if citation not in citations_out:
            citations_out.append(citation)


def _make_search_tool(citation_engine: CitationQueryEngine, citations_out: list[Citation]) -> FunctionTool:
    def search_vault(query: str) -> str:
        response = citation_engine.query(query)
        _collect_citations(response, citations_out)
        return str(response)

    return FunctionTool.from_defaults(
        fn=search_vault,
        name="search_vault",
        description=(
            "Search the user's Obsidian vault for notes relevant to a query. "
            "Returns an answer grounded in and citing specific note excerpts. "
            "Use precise, specific phrasing; call again with different phrasing "
            "if the first search doesn't return what you need."
        ),
    )


async def ask(question: str) -> AnswerWithCitations:
    citations: list[Citation] = []
    citation_engine = CitationQueryEngine.from_args(
        _get_index(),
        similarity_top_k=5,
        citation_chunk_size=512,
    )
    tool = _make_search_tool(citation_engine, citations)
    agent = FunctionAgent(
        tools=[tool],
        llm=Settings.llm,
        system_prompt=SYSTEM_PROMPT,
        streaming=False,
        early_stopping_method="generate",
    )
    try:
        output = await agent.run(question, max_iterations=8)
        answer = str(output).strip()
    except Exception:
        # Smaller free/open models can be unreliable once the iteration cap
        # forces a tool-free final turn: some (e.g. Groq's gpt-oss-20b) try
        # to call the tool anyway, which the provider rejects as an error
        # rather than llama-index catching it, and others just return an
        # empty final message. Either way, fall back to one direct grounded
        # query so the user gets a real (still-cited) answer instead of a
        # 500 or a blank response.
        answer = ""

    if not answer:
        fallback = citation_engine.query(question)
        _collect_citations(fallback, citations)
        answer = str(fallback).strip()

    return AnswerWithCitations(answer=answer, citations=citations)
