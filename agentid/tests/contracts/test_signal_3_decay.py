"""Tests for Signal 3 — Time-Weighted Decay (20% weight)."""

import math


def decay_factor(days_ago: float, lambda_: float = 0.01) -> float:
    """Reference implementation of e^(-λt) decay."""
    return math.exp(-lambda_ * days_ago)


def avm_decay_factor(idle_blocks: int, blocks_per_day: int = 1440) -> int:
    """AVM integer linear approximation: 100 - idle_days * lambda_per_day."""
    idle_days = idle_blocks // blocks_per_day
    lambda_per_day = 1  # 1% per day
    remaining = max(0, 100 - idle_days * lambda_per_day)
    return remaining


class TestTimeWeightedDecay:
    def test_fresh_activity(self):
        """Zero idle time → decay factor ≈ 1.0."""
        factor = decay_factor(0)
        assert factor == pytest.approx(1.0)

    def test_70_days_50pct(self):
        """70 days → ~50% decay (e^(-0.01*70) ≈ 0.497)."""
        factor = decay_factor(70)
        assert 0.45 <= factor <= 0.55

    def test_365_days_negligible(self):
        """365 days → <3% remaining (e^(-3.65) ≈ 0.026)."""
        factor = decay_factor(365)
        assert factor < 0.03

    def test_avm_decay_recent(self):
        """AVM approximation: no idle blocks → 100% score."""
        score = avm_decay_factor(0)
        assert score == 100

    def test_avm_decay_30_days(self):
        """AVM: 30 days idle → score drops by ~30%."""
        score = avm_decay_factor(30 * 1440)
        assert 60 <= score <= 75

    def test_avm_decay_100_days(self):
        """AVM: 100 days idle → score near 0."""
        score = avm_decay_factor(100 * 1440)
        assert score == 0

    def test_pruning_threshold(self):
        """Records older than 365 days contribute < 3% — pruning justified."""
        factor = decay_factor(365)
        assert factor < 0.03

    def test_monotonic_decay(self):
        """Score decreases monotonically with time."""
        scores = [avm_decay_factor(d * 1440) for d in range(0, 101, 10)]
        assert all(scores[i] >= scores[i+1] for i in range(len(scores)-1))


import pytest
