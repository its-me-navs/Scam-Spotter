"""Run from repo root: uvicorn phase2.server:app --port 8001"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.guardrails import redact_detailed      # Phase 1 regex redaction, no LLM code
from .dialogue import Dialogue

STATIC = Path(__file__).resolve().parent / "static"
SID = r"^[A-Za-z0-9_-]+$"
SESSIONS = {}                                    # session_id -> Dialogue object

app = FastAPI(title="Scam Spotter Phase 2 (rule-based)")


class ChatIn(BaseModel):
    message: str = Field(max_length=1000)
    session_id: str = Field(min_length=8, max_length=64, pattern=SID)


class SessionIn(BaseModel):
    session_id: str = Field(min_length=8, max_length=64, pattern=SID)


def get_dialogue(sid):
    if sid not in SESSIONS:
        SESSIONS[sid] = Dialogue()
    return SESSIONS[sid]


@app.post("/api/chat")
def chat(body: ChatIn):
    clean, _ = redact_detailed(body.message)     # hide OTP / phone / card before anything else
    out = get_dialogue(body.session_id).handle(clean)
    return {**out, "echo": clean}


@app.post("/api/why")                            # for the Why? button
def why(body: SessionIn):
    return {"why": get_dialogue(body.session_id).why()}


@app.post("/api/reset")                          # for the New chat button
def reset(body: SessionIn):
    SESSIONS.pop(body.session_id, None)
    return {"ok": True}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")