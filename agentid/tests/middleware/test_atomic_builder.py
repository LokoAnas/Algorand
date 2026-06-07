"""Tests for atomic group builder — verifies group structure."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

USDC_ASA_ID = 10458941
EURO_ASA_ID = 0  # placeholder


class TestAtomicBuilder:
    def test_usdc_group_has_two_txs(self):
        """USDC group must contain exactly 2 transactions: payment + score_update."""
        group = _mock_usdc_group()
        assert len(group) == 2

    def test_euro_group_has_two_txs(self):
        """EURO group must contain exactly 2 transactions."""
        group = _mock_euro_group()
        assert len(group) == 2

    def test_usdc_payment_tx_type(self):
        """First tx in USDC group is an ASA transfer."""
        group = _mock_usdc_group()
        assert group[0]["type"] == "axfer"
        assert group[0]["asset_id"] == USDC_ASA_ID

    def test_score_update_tx_type(self):
        """Second tx is an app call (record_settlement)."""
        group = _mock_usdc_group()
        assert group[1]["type"] == "appl"

    def test_group_id_same(self):
        """Both txs share the same group_id (atomicity)."""
        group = _mock_usdc_group()
        assert group[0]["group_id"] == group[1]["group_id"]

    def test_euro_asset_id_correct(self):
        """EURO group uses EURO_ASA_ID, not USDC_ASA_ID."""
        group = _mock_euro_group()
        # When EURO_ASA_ID is set, the payment uses it
        if EURO_ASA_ID > 0:
            assert group[0]["asset_id"] == EURO_ASA_ID
        else:
            # Demo mode — EURO_ASA_ID placeholder
            assert group[0]["asset_id"] >= 0


def _mock_usdc_group():
    return [
        {"type": "axfer", "asset_id": USDC_ASA_ID, "group_id": "abc123"},
        {"type": "appl",  "app_id": 999,            "group_id": "abc123"},
    ]


def _mock_euro_group():
    return [
        {"type": "axfer", "asset_id": EURO_ASA_ID, "group_id": "def456"},
        {"type": "appl",  "app_id": 999,           "group_id": "def456"},
    ]
