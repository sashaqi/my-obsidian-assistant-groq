from llama_index.core import Settings
from llama_index.core.node_parser import MarkdownNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

import config

_configured = False


def _build_llm():
    if config.LLM_PROVIDER == "gemini":
        from llama_index.llms.google_genai import GoogleGenAI

        return GoogleGenAI(
            model=config.GEMINI_MODEL,
            api_key=config.require_google_api_key(),
            max_tokens=2048,
        )
    if config.LLM_PROVIDER == "groq":
        from llama_index.llms.groq import Groq

        return Groq(
            model=config.GROQ_MODEL,
            api_key=config.require_groq_api_key(),
        )
    if config.LLM_PROVIDER == "anthropic":
        from llama_index.llms.anthropic import Anthropic

        return Anthropic(
            model=config.ANTHROPIC_MODEL,
            api_key=config.require_anthropic_key(),
            max_tokens=2048,
        )
    raise RuntimeError(
        f"Unknown LLM_PROVIDER={config.LLM_PROVIDER!r}. Use 'anthropic', 'gemini', or 'groq'."
    )


def configure_llama_index() -> None:
    global _configured
    if _configured:
        return

    Settings.embed_model = HuggingFaceEmbedding(model_name=config.EMBEDDING_MODEL)
    Settings.llm = _build_llm()
    Settings.node_parser = MarkdownNodeParser()
    _configured = True
