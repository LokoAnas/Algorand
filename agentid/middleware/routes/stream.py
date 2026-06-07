"""
SSE terminal stream for demo visualization.

GET  /api/stream/terminal      — browser EventSource connection
POST /api/stream/terminal/emit — agents push lines (fire-and-forget friendly)
"""

from __future__ import annotations

import asyncio
import json
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()

_clients: list[asyncio.Queue] = []

_VALID_KINDS = frozenset({"log", "ok", "error", "warn", "attacker", "rule", "score", "info", "euro", "slash", "x402"})


class EmitRequest(BaseModel):
    line: str
    kind: str = "log"


@router.get("/api/stream/terminal")
async def stream_terminal():
    """SSE endpoint — streams agent terminal lines to the demo UI."""
    q: asyncio.Queue = asyncio.Queue(maxsize=500)
    _clients.append(q)
    logger.info("SSE client connected (%d total)", len(_clients))

    async def generator():
        try:
            yield f"data: {json.dumps({'line': '▶ terminal stream connected', 'kind': 'info'})}\n\n"
            while True:
                try:
                    item = await asyncio.wait_for(q.get(), timeout=20.0)
                    yield f"data: {json.dumps(item)}\n\n"
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            try:
                _clients.remove(q)
            except ValueError:
                pass
            logger.info("SSE client disconnected (%d remaining)", len(_clients))

    return StreamingResponse(
        generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/api/stream/terminal/emit")
async def emit_terminal_line(body: EmitRequest):
    """Agents call this to push a line to all connected SSE clients."""
    kind = body.kind if body.kind in _VALID_KINDS else "log"
    item = {"line": body.line, "kind": kind}
    for q in list(_clients):
        try:
            q.put_nowait(item)
        except asyncio.QueueFull:
            pass
    return {"ok": True, "clients": len(_clients)}


def emit_to_clients(line: str, kind: str = "log") -> None:
    """Push a line directly to all connected SSE clients (for use by other modules)."""
    kind = kind if kind in _VALID_KINDS else "log"
    item = {"line": line, "kind": kind}
    for q in list(_clients):
        try:
            q.put_nowait(item)
        except asyncio.QueueFull:
            pass
