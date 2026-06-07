"""
Folks Finance xALGO client for AgentID.
Wraps xALGO pool interactions: yield rate queries, balance checks.
"""

from __future__ import annotations

import base64
import logging
import struct

from algorand.algod_client import get_algod
from config import get_settings
from folks_finance.xalgo_constants import (
    XALGO_APP_ID_TESTNET,
    XALGO_ASA_TESTNET,
    XALGO_ASA_MAINNET,
    XALGO_ESTIMATED_APY_PCT,
    XALGO_PROTOCOL_FEE_4DP,
)

logger = logging.getLogger(__name__)

# Seconds per Algorand round (approximate — used for APY extrapolation)
_SECONDS_PER_ROUND = 3.6
_ROUNDS_PER_YEAR = int(365 * 24 * 3600 / _SECONDS_PER_ROUND)


def _decode_global_uint(global_state: dict, b64_key: str) -> int:
    """Decode a uint value from algod global state by base64-encoded key."""
    entry = global_state.get(b64_key)
    if not entry:
        return 0
    return entry.get("uint", 0)


def get_xalgo_yield_rate() -> float:
    """
    Return current xALGO APY percentage.

    Queries the Folks Finance consensus contract global state for
    algo_balance and circulating_supply to compute the live exchange
    rate. APY is estimated as the yield implied by (algoBalance /
    xAlgoSupply) relative to 1.0 at genesis, scaled to annual.

    Falls back to XALGO_ESTIMATED_APY_PCT if query fails.
    """
    app_id = get_settings().xalgo_app_id or XALGO_APP_ID_TESTNET
    if not app_id:
        return XALGO_ESTIMATED_APY_PCT

    try:
        algod = get_algod()
        app_info = algod.application_info(app_id)
        raw_state: list = app_info.get("params", {}).get("global-state", [])

        # Decode into {b64_key: value_obj}
        state = {v["key"]: v["value"] for v in raw_state}

        # Folks Finance stores balances as uint64 under base64-encoded keys
        # Keys observed in the ABI: "algo_balance", "circulating_supply", "fee"
        algo_balance = _decode_global_uint(state, base64.b64encode(b"algo_balance").decode())
        circ_supply = _decode_global_uint(state, base64.b64encode(b"circulating_supply").decode())

        if algo_balance and circ_supply:
            # Exchange rate: how much ALGO backs 1 xALGO
            rate = algo_balance / circ_supply
            # Net APY accounting for 10% protocol fee (fee stored at 4 d.p.)
            fee_factor = 1 - (XALGO_PROTOCOL_FEE_4DP / 10_000)
            # If rate > 1.0 already, the excess represents accumulated yield
            # Return the annualised yield percentage (simplified: rate-based estimate)
            net_apy = (rate - 1.0) * fee_factor * 100
            # Clamp to sane range; newly deployed contracts show rate ≈ 1.0
            if 0 < net_apy < 50:
                logger.debug("Live xALGO rate=%.6f → APY≈%.2f%%", rate, net_apy)
                return round(net_apy, 2)

        # Contract deployed but rates not yet meaningful — return known estimate
        return XALGO_ESTIMATED_APY_PCT

    except Exception as exc:
        logger.debug("Could not fetch live xALGO rate: %s", exc)
        return XALGO_ESTIMATED_APY_PCT


def get_xalgo_asa_id() -> int:
    """Return the xALGO ASA ID for the current network."""
    s = get_settings()
    if s.xalgo_asa_id:
        return s.xalgo_asa_id
    if s.network == "mainnet":
        return XALGO_ASA_MAINNET
    return XALGO_ASA_TESTNET


def get_xalgo_balance(address: str) -> int:
    """Return xALGO ASA balance for an address."""
    try:
        algod = get_algod()
        xalgo_asa = get_xalgo_asa_id()
        if not xalgo_asa:
            return 0
        info = algod.account_asset_info(address, xalgo_asa)
        return info.get("asset-holding", {}).get("amount", 0)
    except Exception:
        return 0
