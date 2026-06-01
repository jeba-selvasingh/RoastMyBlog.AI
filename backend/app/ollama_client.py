from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from app.config import settings


async def ollama_tags_status() -> dict:
    """Lightweight probe: Ollama /api/tags (no model load)."""
    url = f"{settings.ollama_base_url.rstrip('/')}/api/tags"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
            return {"ok": response.status_code == 200, "status_code": response.status_code}
    except Exception as exc:  # pragma: no cover - network
        return {"ok": False, "error": str(exc)}


async def stream_chat(*, system: str, user: str) -> AsyncIterator[str]:
    """Stream assistant tokens from Ollama /api/chat (NDJSON)."""
    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
    body = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": True,
    }
    timeout = httpx.Timeout(settings.ollama_timeout_seconds, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", url, json=body) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if data.get("done"):
                    break
                msg = data.get("message") or {}
                piece = msg.get("content") or ""
                if piece:
                    yield piece
