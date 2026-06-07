"""Structured JSONL logger for all AgentID processes."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def _log_path() -> Path:
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return LOG_DIR / f"app-{day}.jsonl"


def write_entry(msg: str, level: str = "INFO", source: str = "middleware", extra: dict | None = None):
    """Append one JSONL entry to today's log file. Never raises."""
    entry: dict = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "level": level.upper(),
        "source": source,
        "msg": msg,
    }
    if extra:
        entry["extra"] = extra
    try:
        with open(_log_path(), "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass


def log_subprocess_line(line: str, source: str = "subprocess", level: str = "INFO"):
    """Write a subprocess stdout line to the log file (call from task runner)."""
    stripped = line.strip()
    if not stripped:
        return
    low = stripped.lower()
    if any(k in low for k in ("error", "fail", "exception", "traceback")):
        level = "ERROR"
    elif any(k in low for k in ("warn", "warning")):
        level = "WARNING"
    write_entry(stripped, level=level, source=source)


class JsonlHandler(logging.Handler):
    """Python logging.Handler that appends structured JSONL to today's log file."""

    _LEVEL_MAP = {
        logging.DEBUG:    "DEBUG",
        logging.INFO:     "INFO",
        logging.WARNING:  "WARNING",
        logging.ERROR:    "ERROR",
        logging.CRITICAL: "ERROR",
    }

    def __init__(self, source: str = "middleware"):
        super().__init__()
        self._source = source

    def emit(self, record: logging.LogRecord):
        try:
            msg = self.format(record)
            write_entry(msg, level=self._LEVEL_MAP.get(record.levelno, "INFO"), source=self._source)
        except Exception:
            pass


def attach_json_handler(logger: logging.Logger, source: str = "middleware"):
    """Attach JsonlHandler to an existing logger (idempotent)."""
    if any(isinstance(h, JsonlHandler) for h in logger.handlers):
        return
    h = JsonlHandler(source=source)
    h.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(h)
