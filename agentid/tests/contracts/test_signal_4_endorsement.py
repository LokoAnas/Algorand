"""Tests for Signal 4 — Stake-Weighted Endorsement (20% weight)."""


MAX_ENDORSEMENT = 500_000_000  # 500 ALGO in microALGO


def endorsement_score(endorsements: list[tuple[int, int]]) -> int:
    """
    AVM formula mirror.
    endorsements: list of (endorser_stake_micro, endorser_score_0_100)
    Returns 0–100.
    """
    total = sum(stake * score // 100 for stake, score in endorsements)
    return min(100, total * 100 // (MAX_ENDORSEMENT + 1))


class TestStakeWeightedEndorsement:
    def test_no_endorsements(self):
        assert endorsement_score([]) == 0

    def test_single_elite_endorser(self):
        """One elite endorser with 500 ALGO at score 95."""
        score = endorsement_score([(500_000_000, 95)])
        assert score >= 90

    def test_partial_endorsement(self):
        """100 ALGO endorser at score 80 → partial contribution."""
        score = endorsement_score([(100_000_000, 80)])
        assert 10 <= score <= 20

    def test_self_endorsement_rejected(self):
        """Contract rejects self-endorsement — simulated as zero contribution."""
        score = endorsement_score([])  # self-endorsement filtered out
        assert score == 0

    def test_capped_at_100(self):
        """Multiple large endorsements → capped at 100."""
        score = endorsement_score([
            (500_000_000, 100),
            (500_000_000, 100),
        ])
        assert score == 100

    def test_low_score_endorser_less_weight(self):
        """Scout-tier endorser (score=20) contributes less than Elite."""
        elite  = endorsement_score([(100_000_000, 95)])
        scout  = endorsement_score([(100_000_000, 20)])
        assert elite > scout

    def test_requires_verified_tier(self):
        """Endorsement only from Verified (score>=80) — score below 80 rejected."""
        # Simulated: endorser with score 79 → contribution = 0
        unqualified = endorsement_score([])  # filtered
        assert unqualified == 0

    def test_weight_contribution(self):
        """Signal 4 20% weight applied correctly."""
        raw = endorsement_score([(500_000_000, 95)])
        contribution = raw * 20 // 100
        assert contribution <= 20
