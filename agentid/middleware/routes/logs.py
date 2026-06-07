"""Log query API — read structured JSONL log files with filtering."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Query

router = APIRouter(prefix="/api/admin/logs", tags=["logs"])

LOG_DIR = Path(__file__).parent.parent.parent / "logs"


def _read_entries(
    q: str,
    level: str,
    source: str,
    after: str,
    before: str,
    limit: int,
) -> list[dict]:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_files = sorted(LOG_DIR.glob("app-*.jsonl"), reverse=True)
    results: list[dict] = []

    for log_file in log_files:
        try:
            lines = log_file.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for raw in reversed(lines):
            raw = raw.strip()
            if not raw:
                continue
            try:
                e = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = e.get("ts", "")
            if level and e.get("level", "").upper() != level.upper():
                continue
            if source and e.get("source", "") != source:
                continue
            if after and ts <= after:
                continue
            if before and ts >= before:
                continue
            if q:
                q_lower = q.lower()
                if q_lower not in e.get("msg", "").lower():
                    continue
            results.append(e)
            if len(results) >= limit:
                return results

    return results


@router.get("")
def query_logs(
    q: str = Query(default="", description="Substring match on msg"),
    level: str = Query(default="", description="INFO | WARNING | ERROR | DEBUG"),
    source: str = Query(default="", description="middleware | seed | buyer | attack | reset"),
    after: str = Query(default="", description="ISO timestamp — entries strictly after this"),
    before: str = Query(default="", description="ISO timestamp — entries strictly before this"),
    limit: int = Query(default=500, ge=1, le=5000),
):
    entries = _read_entries(q=q, level=level, source=source, after=after, before=before, limit=limit)
    return {"entries": entries, "count": len(entries)}


@router.get("/sources")
def list_sources():
    """Return distinct source values seen in recent log files (for autocomplete)."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    sources: set[str] = set()
    for log_file in sorted(LOG_DIR.glob("app-*.jsonl"), reverse=True)[:7]:
        try:
            for raw in log_file.read_text(encoding="utf-8").splitlines():
                if raw.strip():
                    try:
                        e = json.loads(raw)
                        if s := e.get("source"):
                            sources.add(s)
                    except Exception:
                        pass
        except OSError:
            pass
    return {"sources": sorted(sources)}
