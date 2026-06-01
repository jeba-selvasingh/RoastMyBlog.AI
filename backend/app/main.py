from __future__ import annotations

import base64
import logging
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.agents.base import crewai_available
from app.config import settings
from app.content_prep import redact_pii, truncate_content
from app.ollama_client import ollama_tags_status
from app.orchestration import DebateManager
from app.parsers import parse_docx_bytes, parse_pdf_bytes, parse_text
from app.schemas.models import ReviewRequest, ReviewStartResponse

logger = logging.getLogger("content_court")


@dataclass
class SessionData:
    content: str
    enable_fact_check: bool
    debate_rounds: int
    redact_pii_applied: bool
    redaction_count: int
    content_truncated: bool
    original_content_length: int
    strictness: str
    created_at: float = field(default_factory=time.time)


app = FastAPI(title="The Content Court API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, SessionData] = {}
debate_manager = DebateManager()
_rate_counts: dict[tuple[str, int], int] = defaultdict(int)


def _prune_sessions() -> None:
    now = time.time()
    ttl = settings.session_ttl_seconds
    if ttl <= 0:
        return
    expired = [sid for sid, s in sessions.items() if now - s.created_at > ttl]
    for sid in expired:
        del sessions[sid]
        logger.info("session_expired session_id=%s", sid)


def _check_rate_limit(client_ip: str) -> None:
    limit = settings.rate_limit_per_minute
    if limit <= 0:
        return
    bucket = int(time.time() // 60)
    key = (client_ip, bucket)
    _rate_counts[key] += 1
    if _rate_counts[key] > limit:
        raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")


@app.get("/health")
async def health() -> dict:
    ollama = await ollama_tags_status()
    return {
        "status": "ok",
        "ollama": ollama,
        "crewai_available": crewai_available(),
        "defaults": {
            "debate_rounds": settings.debate_rounds,
            "max_debate_rounds": settings.max_debate_rounds,
            "min_debate_rounds": settings.min_debate_rounds,
            "max_content_chars": settings.max_content_chars,
            "max_upload_bytes": settings.max_upload_bytes,
            "use_ollama_stream": settings.use_ollama_stream,
        },
    }


@app.post("/api/review", response_model=ReviewStartResponse)
def start_review(request: Request, payload: ReviewRequest) -> ReviewStartResponse:
    _prune_sessions()
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip)

    try:
        if payload.content_type == "text":
            content = parse_text(payload.content or "")
        else:
            raw_file = base64.b64decode(payload.file or "", validate=True)
            if len(raw_file) > settings.max_upload_bytes:
                raise HTTPException(
                    status_code=413,
                    detail=f"File exceeds maximum size ({settings.max_upload_bytes} bytes).",
                )
            if payload.content_type == "pdf":
                content = parse_pdf_bytes(raw_file)
            else:
                content = parse_docx_bytes(raw_file)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to process document: {exc}") from exc

    if not content.strip():
        raise HTTPException(status_code=400, detail="Extracted content is empty.")

    redact_count = 0
    text = content
    if payload.redact_pii:
        text, redact_count = redact_pii(text)
    text, truncated, orig_len = truncate_content(text, settings.max_content_chars)

    rounds = payload.debate_rounds if payload.debate_rounds is not None else settings.debate_rounds
    rounds = max(settings.min_debate_rounds, min(settings.max_debate_rounds, rounds))

    session_id = str(uuid.uuid4())
    sessions[session_id] = SessionData(
        content=text,
        enable_fact_check=payload.enable_fact_check,
        debate_rounds=rounds,
        redact_pii_applied=payload.redact_pii,
        redaction_count=redact_count,
        content_truncated=truncated,
        original_content_length=orig_len,
        strictness=payload.strictness,
    )
    logger.info(
        "review_started session_id=%s ip=%s rounds=%s truncated=%s fact_check=%s strictness=%s",
        session_id,
        client_ip,
        rounds,
        truncated,
        payload.enable_fact_check,
        payload.strictness,
    )
    return ReviewStartResponse(session_id=session_id, ws_url=f"/ws/debate/{session_id}")


@app.websocket("/ws/debate/{session_id}")
async def debate_ws(websocket: WebSocket, session_id: str) -> None:
    await websocket.accept()
    session = sessions.pop(session_id, None)
    if session is None:
        await websocket.send_json({"type": "error", "message": "Invalid or expired session_id"})
        await websocket.close(code=1008)
        return

    trial_meta = {
        "debate_rounds": session.debate_rounds,
        "content_truncated": session.content_truncated,
        "original_char_length": session.original_content_length,
        "redact_pii": session.redact_pii_applied,
        "pii_redactions": session.redaction_count,
        "strictness": session.strictness,
        "fact_check": session.enable_fact_check,
    }

    async def send_event(event: dict) -> None:
        await websocket.send_json(event)

    logger.info("debate_ws_start session_id=%s rounds=%s", session_id, session.debate_rounds)
    try:
        await debate_manager.run_debate(
            content=session.content,
            send_event=send_event,
            debate_rounds=session.debate_rounds,
            enable_fact_check=session.enable_fact_check,
            strictness=session.strictness,
            trial_meta=trial_meta,
        )
        await websocket.close(code=1000)
    except WebSocketDisconnect:
        logger.info("debate_ws_disconnect session_id=%s", session_id)
        return
    except Exception as exc:
        logger.exception("debate_ws_error session_id=%s", session_id)
        await websocket.send_json({"type": "error", "message": f"Debate failed: {exc}"})
        await websocket.close(code=1011)
