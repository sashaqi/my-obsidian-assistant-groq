from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent.query_agent import ask

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Obsidian Vault Assistant")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class AskRequest(BaseModel):
    question: str


class CitationOut(BaseModel):
    file: str
    snippet: str


class AskResponse(BaseModel):
    answer: str
    citations: list[CitationOut]


@app.get("/")
def index():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.post("/ask", response_model=AskResponse)
async def ask_endpoint(req: AskRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="question must not be empty")

    result = await ask(question)
    return AskResponse(
        answer=result.answer,
        citations=[CitationOut(file=c.file, snippet=c.snippet) for c in result.citations],
    )
