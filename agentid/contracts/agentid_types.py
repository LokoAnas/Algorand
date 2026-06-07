"""AgentID ARC-4 struct definitions for AVM storage and method signatures."""

from algopy import arc4


class AgentRecord(arc4.Struct):
    """Serialised per-agent state stored in box storage. Key = agent address."""

    # Identity
    did: arc4.String                      # Decentralised Identifier (optional, "" if unset)

    # Settlement counters
    settlement_count: arc4.UInt64         # total settlement attempts recorded
    confirmed_settlements: arc4.UInt64    # successfully confirmed settlements
    total_volume: arc4.UInt64             # cumulative settled amount (microunits)
    unique_counterparty_count: arc4.UInt64

    # Time-weighted activity (Signal 3): approximated incrementally
    # tw_volume = sum(amount * decay_weight) across settlements
    # Stored as integer scaled by 1_000_000 to preserve 6 decimal precision
    time_weighted_volume: arc4.UInt64
    last_update_block: arc4.UInt64

    # Staking (Mechanism 3 / Signal 4 endorsement bond)
    stake_algo: arc4.UInt64              # original ALGO deposited
    xalgo_balance: arc4.UInt64           # xALGO received (yield-bearing)

    # Endorsement aggregated score (Signal 4)
    endorsement_score: arc4.UInt64       # sum(endorser_stake_i * endorser_score_i / 100)

    # Disputes (Signal 5)
    dispute_count: arc4.UInt64           # total disputes filed against this agent
    dispute_volume: arc4.UInt64          # total disputed amount
    pending_dispute_stake: arc4.UInt64   # stake locked in open disputes

    # Reputation Sandbox
    sandbox_scenarios_passed: arc4.UInt64
    sandbox_certified: arc4.Bool

    # Bonus track flags
    euro_attested: arc4.Bool             # set by Quantos oracle

    # Genesis protocol (Phase 0)
    genesis_score: arc4.UInt64           # 50 if in founding cohort, else 0
    genesis_expiry_block: arc4.UInt64    # block after which genesis contribution is negligible

    # Lazy checkpoint cache
    cached_score: arc4.UInt64
    score_cached_at_block: arc4.UInt64

    # Metadata
    is_registered: arc4.Bool
    caution_flag: arc4.Bool              # set when score < 20
    created_at_block: arc4.UInt64


class ScoreResult(arc4.Struct):
    """Return type of read_score() — the full agent reputation snapshot."""

    score: arc4.UInt64                    # 0–100 (integer)
    tier: arc4.UInt8                      # 0=Scout 1=Reliable 2=Trusted 3=Verified 4=Elite

    # Raw signal values (each 0–100)
    signal_finality: arc4.UInt64
    signal_diversity: arc4.UInt64
    signal_decay: arc4.UInt64
    signal_endorsement: arc4.UInt64
    signal_dispute: arc4.UInt64

    # Aggregate stats
    settlement_count: arc4.UInt64
    dispute_count: arc4.UInt64
    total_volume: arc4.UInt64

    # Staking
    stake_algo: arc4.UInt64
    xalgo_balance: arc4.UInt64

    # Flags
    sandbox_certified: arc4.Bool
    sandbox_scenarios: arc4.UInt64
    euro_attested: arc4.Bool
    genesis_score: arc4.UInt64
    genesis_expiry_block: arc4.UInt64
    caution_flag: arc4.Bool

    # Cache metadata
    is_cached: arc4.Bool
    last_update_block: arc4.UInt64


class DisputeRecord(arc4.Struct):
    """A single dispute record. Key = (agent_address + seq_bytes)."""

    disputer: arc4.Address
    disputed_agent: arc4.Address
    tx_amount: arc4.UInt64               # original payment amount disputed
    stake_locked: arc4.UInt64            # 2× tx_amount locked from disputer
    filed_at_block: arc4.UInt64
    resolved: arc4.Bool
    upheld: arc4.Bool                    # true = dispute valid, agent penalised


class EndorsementRecord(arc4.Struct):
    """A single endorsement. Key = endorser_address + endorsee_address."""

    endorser: arc4.Address
    endorsee: arc4.Address
    stake_amount: arc4.UInt64            # ALGO staked by endorser
    endorser_score_at_time: arc4.UInt64  # endorser's score when endorsement filed
    endorsed_at_block: arc4.UInt64
    active: arc4.Bool


class CounterpartyKey(arc4.Struct):
    """Composite box key for tracking unique counterparties. Key = agent + counterparty."""

    agent: arc4.Address
    counterparty: arc4.Address


class GenesisEntry(arc4.Struct):
    """Genesis cohort entry."""

    address: arc4.Address
    score: arc4.UInt64
    expiry_block: arc4.UInt64
    is_set: arc4.Bool
