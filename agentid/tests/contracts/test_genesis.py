"""Tests for the Genesis Protocol."""

GENESIS_SCORE   = 50
DECAY_BLOCKS    = 1_296_000  # ~30 days


def genesis_contribution(blocks_remaining: int) -> int:
    """Genesis bonus = genesis_score * blocks_left // DECAY_BLOCKS."""
    if blocks_remaining <= 0:
        return 0
    return GENESIS_SCORE * blocks_remaining // DECAY_BLOCKS


class TestGenesisProtocol:
    def test_genesis_at_start(self):
        """Right after genesis → full score 50."""
        contribution = genesis_contribution(DECAY_BLOCKS)
        assert contribution == GENESIS_SCORE

    def test_genesis_half_decay(self):
        """After 15 days → ~25 points."""
        contribution = genesis_contribution(DECAY_BLOCKS // 2)
        assert 24 <= contribution <= 26

    def test_genesis_fully_decayed(self):
        """After 30 days → 0."""
        contribution = genesis_contribution(0)
        assert contribution == 0

    def test_genesis_near_expiry(self):
        """Near expiry → very small contribution."""
        contribution = genesis_contribution(1000)  # ~1000/1296000 * 50
        assert contribution <= 1

    def test_genesis_monotonic_decay(self):
        """Contribution decreases over time."""
        contributions = [genesis_contribution(DECAY_BLOCKS - i * 100_000) for i in range(13)]
        assert all(contributions[i] >= contributions[i+1] for i in range(len(contributions)-1))

    def test_genesis_separate_from_earned(self):
        """Genesis score is separate field — not mixed with behavioral score."""
        # Behavioral score example
        behavioral_score = 65
        genesis_bonus    = genesis_contribution(DECAY_BLOCKS // 2)
        total = min(100, behavioral_score + genesis_bonus)
        # Total is additive but capped at 100
        assert total <= 100
        assert total >= behavioral_score

    def test_genesis_not_permanent(self):
        """After full decay period, genesis contributes nothing."""
        assert genesis_contribution(0) == 0
        assert genesis_contribution(-1) == 0
