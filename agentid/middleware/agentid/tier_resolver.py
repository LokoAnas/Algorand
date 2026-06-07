"""Map score to tier info with fee rates and access levels."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TierInfo:
    index: int
    name: str
    colour: str
    fee_rate: float
    score_min: int
    score_max: int
    can_endorse: bool
    requires_cert: bool
    description: str


TIERS: list[TierInfo] = [
    TierInfo(0, "Scout",    "gray",   0.0030,  0,  39, False, False, "Entry level — basic resources only"),
    TierInfo(1, "Reliable", "blue",   0.0015, 40,  64, False, False, "Standard resources, 0.15% fee tier"),
    TierInfo(2, "Trusted",  "purple", 0.0010, 65,  79, False, False, "Premium resources, 0.10% fee tier"),
    TierInfo(3, "Verified", "teal",   0.0005, 80,  94, True,  False, "All resources, can endorse others"),
    TierInfo(4, "Elite",    "gold",   0.0005, 95, 100, True,  False, "Elite — governance voting weight"),
]


def resolve_tier(score: int) -> TierInfo:
    for tier in reversed(TIERS):
        if score >= tier.score_min:
            return tier
    return TIERS[0]


def tier_by_index(index: int) -> TierInfo:
    if 0 <= index < len(TIERS):
        return TIERS[index]
    return TIERS[0]
