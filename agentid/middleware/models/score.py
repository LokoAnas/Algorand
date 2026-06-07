"""Pydantic models for AgentID score data."""

from __future__ import annotations

from pydantic import BaseModel, Field


TIER_NAMES = {0: "Scout", 1: "Reliable", 2: "Trusted", 3: "Verified", 4: "Elite"}
TIER_COLOURS = {0: "gray", 1: "blue", 2: "purple", 3: "teal", 4: "gold"}
FEE_RATES = {0: 0.0030, 1: 0.0015, 2: 0.0010, 3: 0.0005, 4: 0.0005}


class SignalBreakdown(BaseModel):
    signal_1_finality: int = Field(ge=0, le=100)
    signal_2_diversity: int = Field(ge=0, le=100)
    signal_3_decay: int = Field(ge=0, le=100)
    signal_4_endorsement: int = Field(ge=0, le=100)
    signal_5_dispute: int = Field(ge=0, le=100)


class StakeInfo(BaseModel):
    algo_amount: int = 0         # microALGO
    xalgo_balance: int = 0       # xALGO units
    yield_rate_pct: float = 0.0  # current APY from Folks Finance


class AttestationFlags(BaseModel):
    sandbox_certified: bool = False
    sandbox_scenarios_passed: int = 0
    euro_attested: bool = False
    genesis_score: int = 0
    genesis_expiry_block: int = 0


class ScoreResult(BaseModel):
    address: str

    # Core score
    score: int = Field(ge=0, le=100)
    tier_index: int = Field(ge=0, le=4)
    tier_name: str
    fee_rate: float

    # Signal breakdown
    signals: SignalBreakdown

    # Stats
    settlement_count: int
    dispute_count: int
    total_volume: int   # microunits

    # Staking
    stake: StakeInfo

    # Flags
    attestations: AttestationFlags

    # Metadata
    is_cached: bool
    caution_flag: bool
    last_update_block: int

    @classmethod
    def from_contract_tuple(cls, address: str, raw: tuple) -> "ScoreResult":
        """
        Build from the ABI return tuple of read_score().
        Tuple order matches ScoreResult struct field order in agentid_types.py.
        """
        (
            score, tier,
            s1, s2, s3, s4, s5,
            settlement_count, dispute_count, total_volume,
            stake_algo, xalgo_balance,
            sandbox_certified, sandbox_scenarios, euro_attested,
            genesis_score, genesis_expiry_block,
            caution_flag, is_cached, last_update_block,
        ) = raw

        tier_idx = int(tier)
        return cls(
            address=address,
            score=int(score),
            tier_index=tier_idx,
            tier_name=TIER_NAMES.get(tier_idx, "Scout"),
            fee_rate=FEE_RATES.get(tier_idx, 0.003),
            signals=SignalBreakdown(
                signal_1_finality=int(s1),
                signal_2_diversity=int(s2),
                signal_3_decay=int(s3),
                signal_4_endorsement=int(s4),
                signal_5_dispute=int(s5),
            ),
            settlement_count=int(settlement_count),
            dispute_count=int(dispute_count),
            total_volume=int(total_volume),
            stake=StakeInfo(
                algo_amount=int(stake_algo),
                xalgo_balance=int(xalgo_balance),
            ),
            attestations=AttestationFlags(
                sandbox_certified=bool(sandbox_certified),
                sandbox_scenarios_passed=int(sandbox_scenarios),
                euro_attested=bool(euro_attested),
                genesis_score=int(genesis_score),
                genesis_expiry_block=int(genesis_expiry_block),
            ),
            is_cached=bool(is_cached),
            caution_flag=bool(caution_flag),
            last_update_block=int(last_update_block),
        )
