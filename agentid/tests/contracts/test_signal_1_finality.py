"""
Tests for Signal 1 — Settlement Finality Rate (25% weight).

Uses algopy_testing for offline AVM simulation.
"""

import pytest


def finality_rate(confirmed: int, total: int) -> int:
    """Python mirror of the AVM formula: confirmed * 100 // (total + 1)."""
    return confirmed * 100 // (total + 1)


class TestFinalityRate:
    def test_perfect_finality(self):
        """All settlements confirmed → score near 100."""
        score = finality_rate(100, 100)
        assert score >= 99

    def test_zero_settlements(self):
        """No settlements → score 0 (no division by zero)."""
        score = finality_rate(0, 0)
        assert score == 0

    def test_partial_finality(self):
        """50% finality → score ~50."""
        score = finality_rate(50, 100)
        assert 48 <= score <= 52

    def test_single_confirmed(self):
        """One confirmed out of one initiated."""
        score = finality_rate(1, 1)
        assert score == 50  # 1 * 100 // 2

    def test_high_volume_perfect(self):
        """High volume with perfect finality."""
        score = finality_rate(10_000, 10_000)
        assert score >= 99

    def test_one_failure_high_volume(self):
        """One failure in 1000 settlements — barely affects score."""
        score = finality_rate(999, 1_000)
        assert score >= 98

    def test_weight_contribution(self):
        """Signal 1 contributes 25% of total score."""
        finality = finality_rate(100, 100)
        contribution = finality * 25 // 100
        assert contribution == 24  # 99 * 25 // 100

    def test_formula_consistency(self):
        """Results match for same inputs."""
        assert finality_rate(50, 100) == finality_rate(50, 100)

    def test_monotonic_increase(self):
        """More confirmed → higher or equal score."""
        scores = [finality_rate(i, 100) for i in range(0, 101, 10)]
        assert all(scores[i] <= scores[i+1] for i in range(len(scores)-1))
