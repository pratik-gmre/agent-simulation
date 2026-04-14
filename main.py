import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.agent import run_agent
from src.config import get_settings
from src.tools import TOOLS

# ── App ────────────────────────────────────────────────────────
app = FastAPI(
    title="OpenAI Agent",
    description="Simple AI agent with tool-use powered by OpenAI",
    version="0.1.0",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

# ── Request / Response models ──────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    history: list = []

class ChatResponse(BaseModel):
    reply: str
    tool_calls_log: list
    history: list

# ── Routes ──────────────────────────────────────────────────────

@app.get("/")
def serve_ui():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        result = run_agent(req.message, req.history or [])
        return ChatResponse(
            reply=result["reply"],
            tool_calls_log=result["tool_calls_log"],
            history=result["messages"],
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tools")
def list_tools():
    return {
        "tools": [
            {"name": t["function"]["name"], "description": t["function"]["description"]}
            for t in TOOLS
        ]
    }


@app.get("/health")
def health():
    settings = get_settings()
    return {"status": "ok", "model": settings.openai_model}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
