"""Tests for X-AgentID-* response headers."""

import sys
import importlib.util
from pathlib import Path

MIDDLEWARE = Path(__file__).parent.parent.parent / "middleware"
if str(MIDDLEWARE) not in sys.path:
    sys.path.insert(0, str(MIDDLEWARE))

# Import headers directly
_spec = importlib.util.spec_from_file_location(
    "headers_mod",
    MIDDLEWARE / "agentid" / "headers.py",
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
build_agentid_headers = _mod.build_agentid_headers

from models.score import ScoreResult, SignalBreakdown, StakeInfo, AttestationFlags


def _make_score_result(**kwargs):
    defaults = dict(
        address="A" * 58,
        score=94,
        tier_index=4,
        tier_name="Elite",
        fee_rate=0.0005,
        signals=SignalBreakdown(
            signal_1_finality=99, signal_2_diversity=87,
            signal_3_decay=80, signal_4_endorsement=60, signal_5_dispute=100,
        ),
        stake=StakeInfo(algo_amount=500_000_000, xalgo_balance=0, yield_rate_pct=4.5),
        attestations=AttestationFlags(
            euro_attested=True, sandbox_certified=True, sandbox_scenarios_passed=3,
        ),
        settlement_count=312, dispute_count=0, total_volume=500_000_000,
        caution_flag=False, is_cached=False, last_update_block=0,
    )
    defaults.update(kwargs)
    return ScoreResult(**defaults)


class TestAgentIDHeaders:
    def test_score_header_present(self):
        result  = _make_score_result()
        headers = build_agentid_headers(result)
        assert "X-AgentID-Score" in headers
        assert headers["X-AgentID-Score"] == "94"

    def test_tier_header_present(self):
        result  = _make_score_result()
        headers = build_agentid_headers(result)
        assert headers["X-AgentID-Tier"] == "Elite"

    def test_fee_rate_header(self):
        result  = _make_score_result()
        headers = build_agentid_headers(result)
        assert "X-AgentID-Fee-Rate" in headers

    def test_stake_header(self):
        result  = _make_score_result()
        headers = build_agentid_headers(result)
        assert "X-AgentID-Stake" in headers
        assert headers["X-AgentID-Stake"] == "500000000"

    def test_euro_attested_true(self):
        result  = _make_score_result()
        headers = build_agentid_headers(result)
        assert headers.get("X-AgentID-EURO-Attested") == "true"

    def test_euro_attested_false(self):
        result  = _make_score_result(attestations=AttestationFlags(
            euro_attested=False, sandbox_certified=False, sandbox_scenarios_passed=0,
        ))
        headers = build_agentid_headers(result)
        assert headers.get("X-AgentID-EURO-Attested") == "false"

    def test_caution_header(self):
        result  = _make_score_result(score=15, caution_flag=True)
        headers = build_agentid_headers(result)
        assert headers.get("X-AgentID-Caution") == "true"
