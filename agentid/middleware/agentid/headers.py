"""Build X-AgentID-* response headers from a ScoreResult."""

from __future__ import annotations

from models.score import ScoreResult


def build_agentid_headers(result: ScoreResult) -> dict[str, str]:
    """Return the standard AgentID response headers for inclusion in API responses."""
    return {
        "X-AgentID-Score": str(result.score),
        "X-AgentID-Tier": result.tier_name,
        "X-AgentID-Fee-Rate": f"{result.fee_rate:.4f}",
        "X-AgentID-Stake": str(result.stake.algo_amount),
        "X-AgentID-xALGO": str(result.stake.xalgo_balance),
        "X-AgentID-EURO-Attested": str(result.attestations.euro_attested).lower(),
        "X-AgentID-Sandbox-Certified": str(result.attestations.sandbox_certified).lower(),
        "X-AgentID-Caution": str(result.caution_flag).lower(),
        "X-AgentID-Settlement-Count": str(result.settlement_count),
        "X-AgentID-Dispute-Count": str(result.dispute_count),
        "X-AgentID-Cached": str(result.is_cached).lower(),
    }
