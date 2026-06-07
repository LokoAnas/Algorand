"""
GET /api/trust/query — x402-gated trust score endpoint.

Protected by the x402 payment middleware. Returns full ScoreResult for any agent address.
Includes all X-AgentID-* headers in the response.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse

from agentid.contract_client import get_agent_score
from agentid.headers import build_agentid_headers

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/api/trust/query")
async def trust_query(
    request: Request,
    agent: str = Query(..., description="Algorand address of the agent to query"),
) -> JSONResponse:
    """
    Return the trust score for an agent address.
    This endpoint is protected by x402 — callers must pay $0.01 USDC per query.
    The x402 middleware injects payment verification before this handler runs.
    """
    if not agent or len(agent) != 58:
        raise HTTPException(status_code=400, detail="Invalid Algorand address (expected 58 chars)")

    try:
        result = get_agent_score(agent)
    except Exception as exc:
        logger.error("Score fetch failed for %s: %s", agent, exc)
        raise HTTPException(status_code=503, detail=f"Score unavailable: {exc}")

    headers = build_agentid_headers(result)

    return JSONResponse(
        content={
            "agent": result.address,
            "score": result.score,
            "tier": result.tier_name,
            "tier_index": result.tier_index,
            "fee_rate": result.fee_rate,
            "signals": result.signals.model_dump(),
            "settlement_count": result.settlement_count,
            "dispute_count": result.dispute_count,
            "total_volume": result.total_volume,
            "stake": result.stake.model_dump(),
            "attestations": result.attestations.model_dump(),
            "is_cached": result.is_cached,
            "caution_flag": result.caution_flag,
            "last_update_block": result.last_update_block,
        },
        headers=headers,
    )
