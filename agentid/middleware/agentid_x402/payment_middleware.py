"""
x402 payment middleware configuration for AgentID.

Registers:
  - USDC x402 payment gate on /api/trust/query
  - Dynamic fee tier per buyer score
  - 402 Insufficient Trust Score when buyer score < floor
  - X-AgentID-* headers on every response
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import Request, Response
from fastapi.responses import JSONResponse

# Algorand CAIP-2 network identifiers (genesis hash based — fixed values)
ALGORAND_TESTNET_CAIP2 = "algorand:SGO1GKSzyE7IEPItTxCByw9x8FmnrCDexi9/cOUJOiI="
ALGORAND_MAINNET_CAIP2 = "algorand:wGHE2Pwdvd7S12BL5FaOP20EGYesN73ktiC1qzkkit8="

from x402.mechanisms.avm.exact.server import ExactAvmScheme
from x402 import ResourceConfig
from x402.http.types import RouteConfig, PaymentOption

from agentid.contract_client import get_agent_score
from agentid.headers import build_agentid_headers
from agentid_x402.fee_engine import score_to_fee_rate
from config import get_settings

logger = logging.getLogger(__name__)


def get_protected_routes(
    receiver_address: str,
    score_floor: int = 60,
) -> dict[str, RouteConfig]:
    """
    Build the x402 routes config for FastAPI payment_middleware_from_config.
    Uses proper RouteConfig / PaymentOption types so accepts[] is populated.
    """
    s = get_settings()
    usdc_asa_id = s.usdc_asa_id
    euro_asa_id = s.euro_asa_id

    usdc_option = PaymentOption(
        scheme="exact",
        network=ALGORAND_TESTNET_CAIP2,
        pay_to=receiver_address,
        price="$0.01",
        extra={
            "asset_id": usdc_asa_id,
            "score_floor": score_floor,
        },
    )

    accepts: list[PaymentOption] = [usdc_option]

    # EURD option — mainnet only (Quantoz does not support testnet)
    if euro_asa_id:
        euro_receiver = s.quantoz_address or receiver_address
        accepts.append(PaymentOption(
            scheme="exact",
            network=ALGORAND_MAINNET_CAIP2,
            pay_to=euro_receiver,
            price="€0.01",
            extra={
                "asset_id": euro_asa_id,
                "score_floor": score_floor,
                "currency": "EURD",
                "decimals": 2,
            },
        ))

    return {
        "GET /api/trust/query": RouteConfig(
            accepts=accepts,
            description="AgentID trust score query — $0.01 USDC per lookup",
            mime_type="application/json",
        )
    }


async def agentid_trust_check_middleware(
    request: Request,
    call_next,
    score_floor: int = 60,
) -> Response:
    """
    FastAPI middleware that:
    1. Reads buyer's AgentID score from the X-AgentID-Agent header
    2. Returns 402 if score < floor
    3. Passes X-AgentID-* headers on the response
    """
    buyer_address = request.headers.get("X-AgentID-Agent") or request.headers.get("X-Buyer-Address")

    if buyer_address:
        try:
            result = get_agent_score(buyer_address)
            buyer_score = result.score

            if buyer_score < score_floor:
                return JSONResponse(
                    status_code=402,
                    content={
                        "error": "Insufficient Trust Score",
                        "code": "AGENTID_SCORE_TOO_LOW",
                        "required_score": score_floor,
                        "your_score": buyer_score,
                        "your_tier": result.tier_name,
                        "message": (
                            f"Your AgentID score ({buyer_score}) is below the minimum "
                            f"required ({score_floor}). Improve your on-chain reputation "
                            f"to access this resource."
                        ),
                    },
                    headers={
                        **build_agentid_headers(result),
                        "X-AgentID-Required-Score": str(score_floor),
                    },
                )

            response = await call_next(request)

            # Inject AgentID headers into response
            for k, v in build_agentid_headers(result).items():
                response.headers[k] = v

            return response

        except Exception as exc:
            logger.warning("AgentID check failed for %s: %s", buyer_address, exc)

    return await call_next(request)


def get_avm_scheme_registration(receiver_address: str) -> dict[str, Any]:
    """Return x402 scheme registration for the AVM exact scheme."""
    return {
        "network": "algorand:*",
        "server": ExactAvmScheme(),
    }
