from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from threading import Lock
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.graph.builder import build_graph

app = FastAPI(title="Movie Recommendation Agent API", version="1.0.0")

_graph = build_graph()
_sessions: dict[str, dict[str, Any]] = {}
_lock = Lock()

BASE_STATE: dict[str, Any] = {
    "user_input": "",
    "chat_history": [],
    "preferences": {},
    "constraints": {},
    "action": "",
    "clarification_question": None,
    "retrieved_movies": [],
    "response": None,
    "recommendations": [],
    "last_feedback": None,
}

WEB_DIR = Path(__file__).parent / "web"
app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    action: str
    response: str
    clarification_question: str | None = None
    preferences: dict[str, Any]
    retrieved_movies: list[dict[str, Any]]


class ResetResponse(BaseModel):
    session_id: str
    status: str


def _new_state() -> dict[str, Any]:
    return deepcopy(BASE_STATE)


def _get_session_state(session_id: str | None) -> tuple[str, dict[str, Any]]:
    with _lock:
        if session_id and session_id in _sessions:
            return session_id, deepcopy(_sessions[session_id])

        sid = session_id or str(uuid4())
        state = _new_state()
        _sessions[sid] = deepcopy(state)
        return sid, state


def _save_session_state(session_id: str, state: dict[str, Any]) -> None:
    with _lock:
        _sessions[session_id] = deepcopy(state)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    session_id, state = _get_session_state(payload.session_id)

    state["user_input"] = payload.message.strip()
    if not state["user_input"]:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    state.setdefault("chat_history", []).append({"role": "user", "content": state["user_input"]})

    result = _graph.invoke(state)

    action = str(result.get("action") or "chat")
    response_text = (result.get("clarification_question") if action == "ask" else result.get("response")) or ""

    result.setdefault("chat_history", []).append({"role": "assistant", "content": response_text})

    _save_session_state(session_id, result)

    return ChatResponse(
        session_id=session_id,
        action=action,
        response=response_text,
        clarification_question=result.get("clarification_question"),
        preferences=result.get("preferences", {}),
        retrieved_movies=[
            {
                "title": getattr(m, "metadata", {}).get("title", "") if not isinstance(m, dict) else m.get("title", ""),
                "year": getattr(m, "metadata", {}).get("year") if not isinstance(m, dict) else m.get("year"),
                "genres": getattr(m, "metadata", {}).get("genres", []) if not isinstance(m, dict) else m.get("genres", []),
            }
            for m in result.get("retrieved_movies", [])
        ],
    )


@app.post("/api/session/{session_id}/reset", response_model=ResetResponse)
def reset_session(session_id: str) -> ResetResponse:
    with _lock:
        _sessions[session_id] = _new_state()
    return ResetResponse(session_id=session_id, status="reset")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
