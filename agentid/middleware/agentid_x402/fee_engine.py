"""
Mechanism 2: Dynamic Fee Compression.
Maps AgentID score to facilitator fee rate. Excellence lowers fees.
"""

from __future__ import annotations


FEE_SCHEDULE: list[tuple[int, float, str]] = [
    (90, 0.0005, "Elite/Verified tier — 0.05%"),
    (65, 0.0010, "Trusted tier — 0.10%"),
    (50, 0.0015, "Reliable tier — 0.15%"),
    (0,  0.0030, "Scout tier — 0.30%"),
]


def score_to_fee_rate(score: int) -> float:
    """Return the facilitator fee rate for the given score (0–100)."""
    for threshold, rate, _ in FEE_SCHEDULE:
        if score >= threshold:
            return rate
    return 0.0030


def score_to_fee_description(score: int) -> str:
    for threshold, _, desc in FEE_SCHEDULE:
        if score >= threshold:
            return desc
    return "Scout tier — 0.30%"


def fee_rate_to_bps(fee_rate: float) -> int:
    """Convert fee rate (0.0005) to basis points (5)."""
    return round(fee_rate * 10_000)
