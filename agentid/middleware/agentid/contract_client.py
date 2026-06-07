"""
Read AgentID contract state from Algorand testnet box storage.
Uses local cache (TTL = STALENESS_WINDOW_BLOCKS) to stay under 50ms.
"""

from __future__ import annotations

import asyncio
import logging
import time
from functools import lru_cache
from threading import Lock
from typing import Any

from algosdk.abi import ABIType, Method
from algosdk.v2client.algod import AlgodClient

from algorand.algod_client import get_algod, get_current_block
from config import get_settings
from models.score import ScoreResult

logger = logging.getLogger(__name__)

# In-memory score cache: address → (ScoreResult, cached_at_block, cached_at_time)
_score_cache: dict[str, tuple[ScoreResult, int, float]] = {}
_cache_lock = Lock()

# ARC-4 ScoreResult ABI type — matches agentid_types.ScoreResult struct field order
# (score, tier, s1, s2, s3, s4, s5, settlement_count, dispute_count, total_volume,
#  stake_algo, xalgo_balance, sandbox_certified, sandbox_scenarios, euro_attested,
#  genesis_score, genesis_expiry_block, caution_flag, is_cached, last_update_block)
SCORE_RESULT_ABI = ABIType.from_string(
    "(uint64,uint8,uint64,uint64,uint64,uint64,uint64,"
    "uint64,uint64,uint64,uint64,uint64,"
    "bool,uint64,bool,uint64,uint64,bool,bool,uint64)"
)

# Method selector for read_score(address)
READ_SCORE_ABI = "(address)(uint64,uint8,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,bool,uint64,bool,uint64,uint64,bool,bool,uint64)"


def get_agent_score(address: str) -> ScoreResult:
    """
    Return agent score. Uses local cache if fresh; calls on-chain refresh if stale.
    Sub-50ms target via caching.
    """
    s = get_settings()
    staleness = s.staleness_window_blocks

    with _cache_lock:
        cached = _score_cache.get(address)

    if cached is not None:
        result, cached_block, _ = cached
        try:
            current_block = get_current_block()
            # If block height unavailable (0) or within staleness window, use cache
            if current_block == 0 or (current_block - cached_block) <= staleness:
                logger.debug("Score cache hit for %s", address)
                return result
        except Exception:
            return result

    # Cache miss or stale — call refresh_score on-chain
    result = _fetch_score_from_chain(address)
    current_block = get_current_block()

    with _cache_lock:
        _score_cache[address] = (result, current_block, time.monotonic())

    return result


def _fetch_score_from_chain(address: str) -> ScoreResult:
    """Read on-chain score by dry-running refresh_score() against live box state."""
    s = get_settings()
    if s.contract_app_id == 0:
        logger.warning("CONTRACT_APP_ID not set — returning default score 0")
        return _default_score(address)

    algod = get_algod()

    try:
        from algosdk.atomic_transaction_composer import AtomicTransactionComposer
        from algosdk.abi import Method as ABIMethod
        from algosdk.v2client.models.simulate_request import SimulateRequest
        from algorand.signer import get_signer

        sender_address, signer = get_signer()
        sp = algod.suggested_params()
        sp.flat_fee = True
        sp.fee = 1_000

        atc = AtomicTransactionComposer()
        method = ABIMethod.from_signature(
            "refresh_score(address)(uint64,uint8,uint64,uint64,uint64,uint64,"
            "uint64,uint64,uint64,uint64,uint64,uint64,bool,uint64,bool,uint64,"
            "uint64,bool,bool,uint64)"
        )
        atc.add_method_call(
            app_id=s.contract_app_id,
            method=method,
            sender=sender_address,
            sp=sp,
            signer=signer,
            method_args=[address],
            boxes=[(s.contract_app_id, _address_to_box_key(address))],
        )

        # Dry-run against live chain state — no fee charged, not broadcast
        sim_request = SimulateRequest(
            txn_groups=[],
            allow_more_logs=True,
            extra_opcode_budget=320_000,
            allow_empty_signatures=True,
        )
        sim_response = atc.simulate(algod, sim_request)

        if sim_response.abi_results:
            raw_tuple = sim_response.abi_results[0].return_value
            score_result = ScoreResult.from_contract_tuple(address, raw_tuple)
            logger.info(
                "Score for %s: %d (%s) — read from chain",
                address, score_result.score, score_result.tier_name,
            )
            return score_result

        logger.warning("Chain read returned no ABI results for %s", address)
        return _default_score(address)

    except Exception as exc:
        logger.error("Failed to fetch score for %s: %s", address, exc)
        return _default_score(address)


def _address_to_box_key(address: str) -> bytes:
    """Convert an Algorand address to its box key including the 'ag_' prefix."""
    from algosdk import encoding
    return b"ag_" + encoding.decode_address(address)


def _default_score(address: str) -> ScoreResult:
    """Return a zero-score placeholder when the contract is unreachable."""
    from models.score import SignalBreakdown, StakeInfo, AttestationFlags
    return ScoreResult(
        address=address,
        score=0,
        tier_index=0,
        tier_name="Scout",
        fee_rate=0.003,
        signals=SignalBreakdown(
            signal_1_finality=0,
            signal_2_diversity=0,
            signal_3_decay=0,
            signal_4_endorsement=0,
            signal_5_dispute=0,
        ),
        settlement_count=0,
        dispute_count=0,
        total_volume=0,
        stake=StakeInfo(),
        attestations=AttestationFlags(),
        is_cached=False,
        caution_flag=False,
        last_update_block=0,
    )


def invalidate_cache(address: str) -> None:
    with _cache_lock:
        _score_cache.pop(address, None)
