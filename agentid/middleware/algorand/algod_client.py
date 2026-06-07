"""Algod + indexer client factory with automatic fallback."""

from __future__ import annotations

import logging

import httpx
from algosdk.v2client import algod, indexer

from config import get_settings

logger = logging.getLogger(__name__)

_algod: algod.AlgodClient | None = None
_indexer: indexer.IndexerClient | None = None

# Direct httpx calls — bypasses algosdk's X-Algo-Api-Token header which
# causes 403 on public nodes (algonode) when the token field is empty.
_ALGOD_HEADERS = {"User-Agent": "agentid/1.0"}


def algod_get(path: str) -> dict:
    """HTTP GET against algod, bypassing the algosdk client headers."""
    s = get_settings()
    url = s.algod_url.rstrip("/") + path
    try:
        r = httpx.get(url, headers=_ALGOD_HEADERS, timeout=10)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as exc:
        # Fallback to algonode if primary fails
        fallback = "https://testnet-api.algonode.cloud"
        if fallback not in url:
            r2 = httpx.get(fallback + path, headers=_ALGOD_HEADERS, timeout=10)
            r2.raise_for_status()
            return r2.json()
        raise


def get_algod() -> algod.AlgodClient:
    global _algod
    if _algod is None:
        s = get_settings()
        _algod = algod.AlgodClient(s.algod_token, s.algod_url)
        try:
            _algod.health()
        except Exception:
            logger.warning("Primary Algod unreachable, switching to fallback")
            _algod = algod.AlgodClient("", "https://testnet-api.algonode.cloud")
    return _algod


def get_indexer() -> indexer.IndexerClient:
    global _indexer
    if _indexer is None:
        _indexer = indexer.IndexerClient(
            "", "https://testnet-idx.algonode.cloud"
        )
    return _indexer


def get_current_block() -> int:
    try:
        data = algod_get("/v2/status")
        return data.get("last-round", 0)
    except Exception:
        try:
            return get_algod().status()["last-round"]
        except Exception:
            return 0  # graceful fallback — caller handles 0
