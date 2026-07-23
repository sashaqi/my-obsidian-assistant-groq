import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent

VAULT_PATH = os.environ.get("OBSIDIAN_VAULT_PATH")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

STORAGE_DIR = ROOT_DIR / "data" / "storage"
LOGS_DIR = ROOT_DIR / "logs"

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# "anthropic" (paid, no data used for training), "gemini" (free tier, but
# Google may use free-tier prompts/data to improve their products), or "groq"
# (free tier, hosts open models like Llama 3.3).
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "anthropic")
ANTHROPIC_MODEL = "claude-sonnet-5"
GEMINI_MODEL = "gemini-2.5-flash"
GROQ_MODEL = "openai/gpt-oss-20b"

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8420


def require_vault_path() -> Path:
    if not VAULT_PATH:
        raise RuntimeError(
            "OBSIDIAN_VAULT_PATH is not set. Copy .env.example to .env and fill it in."
        )
    path = Path(VAULT_PATH).expanduser().resolve()
    if not path.is_dir():
        raise RuntimeError(f"OBSIDIAN_VAULT_PATH does not point to a directory: {path}")
    return path


def require_anthropic_key() -> str:
    if not ANTHROPIC_API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return ANTHROPIC_API_KEY


def require_google_api_key() -> str:
    if not GOOGLE_API_KEY:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return GOOGLE_API_KEY


def require_groq_api_key() -> str:
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return GROQ_API_KEY
