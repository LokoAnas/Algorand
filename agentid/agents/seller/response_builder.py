"""
AgentID Seller — Response Builder
Constructs standardised API responses with X-AgentID-* headers for every
data endpoint served by the seller agent.

Usage::

    from response_builder import build_response
    payload, headers = build_response(
        data={"foo": "bar"},
        agent_address=SELLER_ADDRESS,
        confirmed_round="12345678",
        score_result=score,           # optional — may be None
    )
    return JSONResponse(content=payload, headers=headers)
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

_HERE = Path(__file__).parent
_ROOT = _HERE.parent.parent
load_dotenv(_ROOT / ".env", override=False)
load_dotenv(_HERE / ".env", override=True)

SELLER_ADDRESS: str = os.environ.get("SELLER_ADDRESS", "")
CONTRACT_APP_ID: int = int(os.environ.get("CONTRACT_APP_ID", "0"))

# Tier names mirrored from the middleware model
_TIER_NAMES: dict[int, str] = {
    0: "Scout",
    1: "Reliable",
    2: "Trusted",
    3: "Verified",
    4: "Elite",
}

_FEE_RATES: dict[int, float] = {
    0: 0.0030,
    1: 0.0015,
    2: 0.0010,
    3: 0.0005,
    4: 0.0005,
}


@dataclass
class AgentScoreSnapshot:
    """Lightweight representation of an agent's score for response injection."""
    score: int = 0
    tier_index: int = 0
    tier_name: str = "Scout"
    fee_rate: float = 0.003
    settlement_count: int = 0
    dispute_count: int = 0
    stake_algo: int = 0
    euro_attested: bool = False
    sandbox_certified: bool = False
    caution_flag: bool = False
    is_cached: bool = False

    @classmethod
    def from_contract_tuple(cls, raw: tuple) -> "AgentScoreSnapshot":
        """
        Build from the ABI return tuple of read_score() / refresh_score().
        Tuple positions match agentid_types.ScoreResult field order.
        """
        (
            score, tier,
            _s1, _s2, _s3, _s4, _s5,
            settlement_count, dispute_count, total_volume,
            stake_algo, _xalgo,
            sandbox_certified, sandbox_scenarios, euro_attested,
            _genesis_score, _genesis_expiry,
            caution_flag, is_cached, _last_update_block,
        ) = raw
        tier_idx = int(tier)
        return cls(
            score=int(score),
            tier_index=tier_idx,
            tier_name=_TIER_NAMES.get(tier_idx, "Scout"),
            fee_rate=_FEE_RATES.get(tier_idx, 0.003),
            settlement_count=int(settlement_count),
            dispute_count=int(dispute_count),
            stake_algo=int(stake_algo),
            euro_attested=bool(euro_attested),
            sandbox_certified=bool(sandbox_certified),
            caution_flag=bool(caution_flag),
            is_cached=bool(is_cached),
        )

    @classmethod
    def default(cls) -> "AgentScoreSnapshot":
        return cls()


def build_agentid_headers(
    agent_address: str,
    confirmed_round: str,
    score: AgentScoreSnapshot | None = None,
    asset_id: int = 10458941,
) -> dict[str, str]:
    """
    Return the full set of X-AgentID-* response headers.
    These are injected on every response from the seller agent so that
    downstream consumers and monitoring tools can inspect reputation state.
    """
    sc = score or AgentScoreSnapshot.default()
    return {
        "X-AgentID-Agent": agent_address,
        "X-AgentID-Score": str(sc.score),
        "X-AgentID-Tier": sc.tier_name,
        "X-AgentID-Fee-Rate": f"{sc.fee_rate:.4f}",
        "X-AgentID-Stake": str(sc.stake_algo),
        "X-AgentID-EURO-Attested": str(sc.euro_attested).lower(),
        "X-AgentID-Sandbox-Certified": str(sc.sandbox_certified).lower(),
        "X-AgentID-Caution": str(sc.caution_flag).lower(),
        "X-AgentID-Settlement-Count": str(sc.settlement_count),
        "X-AgentID-Dispute-Count": str(sc.dispute_count),
        "X-AgentID-Cached": str(sc.is_cached).lower(),
        "X-AgentID-Confirmed-Round": confirmed_round,
        "X-AgentID-Contract-App-ID": str(CONTRACT_APP_ID),
        "X-AgentID-Asset-ID": str(asset_id),
    }


def build_response(
    data: dict[str, Any],
    agent_address: str,
    confirmed_round: str,
    score: AgentScoreSnapshot | None = None,
    buyer_address: str = "",
    asset_id: int = 10458941,
) -> tuple[dict[str, Any], dict[str, str]]:
    """
    Build the full (payload, headers) pair for a seller data response.

    Args:
        data:             The domain data to return to the caller.
        agent_address:    The seller's Algorand address.
        confirmed_round:  The Algorand block in which the settlement was confirmed.
        score:            Optional live score snapshot for the seller.
        buyer_address:    The buyer's Algorand address (from payment headers).
        asset_id:         ASA ID used for payment (USDC or EURO).

    Returns:
        (payload_dict, headers_dict) — pass directly to JSONResponse.
    """
    sc = score or AgentScoreSnapshot.default()

    payload: dict[str, Any] = {
        "data": data,
        "agent": {
            "id": "seller-A",
            "address": agent_address,
            "contract_app_id": CONTRACT_APP_ID,
            "tier": sc.tier_name,
            "score": sc.score,
        },
        "block": confirmed_round,
        "score": {
            "value": sc.score,
            "tier": sc.tier_name,
            "fee_rate": sc.fee_rate,
            "settlement_count": sc.settlement_count,
            "dispute_count": sc.dispute_count,
            "stake_algo_micro": sc.stake_algo,
            "euro_attested": sc.euro_attested,
            "sandbox_certified": sc.sandbox_certified,
            "caution_flag": sc.caution_flag,
            "is_cached": sc.is_cached,
        },
        "payment": {
            "buyer": buyer_address or "unknown",
            "asset_id": asset_id,
            "confirmed_round": confirmed_round,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    }

    headers = build_agentid_headers(
        agent_address=agent_address,
        confirmed_round=confirmed_round,
        score=sc,
        asset_id=asset_id,
    )

    return payload, headers


# ──────────────────────────────────────────────────────────────────────────────
# Demo weather data factory — convenience for seller_agent.py
# ──────────────────────────────────────────────────────────────────────────────

def demo_weather_data() -> dict[str, Any]:
    """Return a realistic demo weather-market payload."""
    return {
        "market": "ALGO/USDC",
        "price_usd": 0.1842,
        "24h_change_pct": 2.37,
        "volume_24h_usdc": 4_812_500,
        "weather": {
            "location": "Munich, DE",
            "temp_c": 21.4,
            "condition": "Partly cloudy",
            "wind_kph": 14,
            "humidity_pct": 61,
            "uv_index": 4,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "AgentID Seller-A Demo Feed",
    }
