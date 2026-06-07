"""Tests for middleware fee engine — score → fee tier mapping."""

import sys
import pytest
import importlib.util
from pathlib import Path

# Import fee_engine directly to avoid x402/ namespace collision
_spec = importlib.util.spec_from_file_location(
    "fee_engine",
    Path(__file__).parent.parent.parent / "middleware" / "x402" / "fee_engine.py",
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

score_to_fee_rate   = _mod.score_to_fee_rate
score_to_fee_description = _mod.score_to_fee_description
fee_rate_to_bps     = _mod.fee_rate_to_bps


class TestFeeEngine:
    def test_elite_fee(self):
        assert score_to_fee_rate(95) == pytest.approx(0.0005)
        assert score_to_fee_rate(100) == pytest.approx(0.0005)

    def test_trusted_fee(self):
        rate = score_to_fee_rate(65)
        assert rate == pytest.approx(0.001)

    def test_reliable_fee(self):
        rate = score_to_fee_rate(50)
        assert rate == pytest.approx(0.0015)

    def test_scout_fee(self):
        rate = score_to_fee_rate(0)
        assert rate == pytest.approx(0.003)
        rate2 = score_to_fee_rate(39)
        assert rate2 == pytest.approx(0.003)

    def test_fee_to_bps(self):
        assert fee_rate_to_bps(0.0005) == 5
        assert fee_rate_to_bps(0.003)  == 30

    def test_fee_decreases_with_score(self):
        assert score_to_fee_rate(90) < score_to_fee_rate(60)
        assert score_to_fee_rate(60) < score_to_fee_rate(30)

    def test_boundary_score_90(self):
        assert score_to_fee_rate(90) == pytest.approx(0.0005)

    def test_boundary_score_65(self):
        assert score_to_fee_rate(65) == pytest.approx(0.001)
