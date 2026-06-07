"""GET /health — liveness and readiness check."""

from __future__ import annotations

import time

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from algorand.algod_client import get_algod, get_current_block
from config import get_settings

router = APIRouter()

_start_time = time.time()


@router.get("/health")
async def health() -> JSONResponse:
    s = get_settings()

    try:
        block = get_current_block()
        algod_ok = True
    except Exception:
        block = -1
        algod_ok = False

    return JSONResponse({
        "status": "ok" if algod_ok else "degraded",
        "uptime_seconds": round(time.time() - _start_time),
        "network": s.network,
        "contract_app_id": s.contract_app_id,
        "algod_url": s.algod_url,
        "facilitator_url": s.facilitator_url,
        "algod_ok": algod_ok,
        "block_height": block,
        "usdc_asa_id": s.usdc_asa_id,
        "euro_asa_id": s.euro_asa_id,
        "payment_modes": {
            "usdc": {
                "ready": bool(s.avm_address),
                "network": "testnet",
                "asset_id": s.usdc_asa_id,
            },
            "eurd": {
                "ready": bool(s.euro_asa_id and s.quantoz_address),
                "network": "mainnet",
                "asset_id": s.euro_asa_id,
                "quantoz_address_set": bool(s.quantoz_address),
            },
        },
    })
