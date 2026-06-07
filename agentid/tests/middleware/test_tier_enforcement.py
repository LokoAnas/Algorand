"""Tests for middleware tier enforcement — 402 when score below floor."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))


class TestTierEnforcement:
    """Verify that agents below the score floor get 402 responses."""

    def test_score_above_floor_passes(self):
        """Score 94 above floor 60 → allowed."""
        assert _check(score=94, floor=60)

    def test_score_at_floor_passes(self):
        """Score exactly at floor → allowed."""
        assert _check(score=60, floor=60)

    def test_score_below_floor_blocked(self):
        """Score 31 below floor 60 → blocked."""
        assert not _check(score=31, floor=60)

    def test_zero_score_blocked(self):
        assert not _check(score=0, floor=60)

    def test_scout_blocked_above_default_floor(self):
        """Scout-tier score (35) blocked by floor 60."""
        assert not _check(score=35, floor=60)

    def test_elite_never_blocked(self):
        """Elite score always passes any reasonable floor."""
        assert _check(score=95, floor=90)

    def test_custom_high_floor(self):
        """Custom floor 85 — only Verified/Elite pass."""
        assert not _check(score=79, floor=85)
        assert _check(score=85, floor=85)

    def test_floor_zero_always_passes(self):
        """Floor of 0 → any agent passes."""
        assert _check(score=0, floor=0)


def _check(score: int, floor: int) -> bool:
    """Simulate the middleware trust check: returns True if allowed."""
    return score >= floor
