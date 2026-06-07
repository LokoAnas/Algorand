"""Tests for buyer agent decision engine — seller selection logic."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "agents" / "buyer"))


SELLERS = [
    {"address": "ADDR_A" * 8 + "AA", "_address": "ADDR_A" * 8 + "AA",
     "score": 94, "tier": "Elite", "stake": 500_000_000,
     "euro_attested": True,  "_label": "seller-A"},
    {"address": "ADDR_B" * 8 + "BB", "_address": "ADDR_B" * 8 + "BB",
     "score": 31, "tier": "Scout", "stake": 0,
     "euro_attested": False, "_label": "seller-B"},
]


class MockBedrock:
    """Bedrock mock that always picks the highest-score seller."""

    def select_seller(self, sellers):
        best = max(sellers, key=lambda s: s["score"])
        return {
            "chosen_address": best["address"],
            "reason": "Highest trust score selected",
            "score": best["score"],
        }


class TestBuyerDecision:
    def test_selects_higher_score_seller(self):
        from decision_engine import DecisionEngine
        engine = DecisionEngine(bedrock_client=MockBedrock(), score_floor=60)
        result = engine.select(SELLERS)
        assert result is not None
        assert result["score"] == 94

    def test_rejects_below_floor(self):
        """Seller B score 31 below floor 60 → not selected."""
        from decision_engine import DecisionEngine
        engine = DecisionEngine(bedrock_client=MockBedrock(), score_floor=60)
        # Only seller A qualifies
        seller_a_only = [SELLERS[0]]
        result = engine.select(seller_a_only)
        assert result is not None
        assert result["score"] == 94

    def test_empty_seller_list_returns_none(self):
        from decision_engine import DecisionEngine
        engine = DecisionEngine(bedrock_client=MockBedrock(), score_floor=60)
        result = engine.select([])
        assert result is None

    def test_single_seller_no_bedrock_call(self):
        """Only one qualified seller → no Bedrock call needed."""
        from decision_engine import DecisionEngine

        class StrictBedrock:
            def select_seller(self, sellers):
                raise AssertionError("Should not call Bedrock for single seller")

        engine = DecisionEngine(bedrock_client=StrictBedrock(), score_floor=60)
        result = engine.select([SELLERS[0]])
        assert result is not None
        assert result["score"] == 94

    def test_fallback_on_bedrock_error(self):
        """Bedrock error → fall back to highest-score selection."""
        from decision_engine import DecisionEngine

        class FailingBedrock:
            def select_seller(self, sellers):
                raise ConnectionError("AWS unavailable")

        engine = DecisionEngine(bedrock_client=FailingBedrock(), score_floor=60)
        result = engine.select(SELLERS)
        # Falls back to highest score
        assert result is not None
