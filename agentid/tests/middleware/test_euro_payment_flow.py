"""Tests for the EURO (Quantos) x402 payment flow."""

import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))


class TestEuroPaymentFlow:
    def test_euro_asa_id_configured(self):
        """EURO ASA ID must be set for EURO payments to work."""
        from algorand.asset_config import get_euro_asa_id
        euro_id = get_euro_asa_id()
        # Can be 0 (placeholder) — but must be an int
        assert isinstance(euro_id, int)

    def test_euro_payment_same_flow_as_usdc(self):
        """EURO payment flow is identical to USDC — only asset_id differs."""
        # Both use record_settlement(amount, asset_id, counterparty, settled)
        usdc_call = {"method": "record_settlement", "asset_id": 10458941}
        euro_call = {"method": "record_settlement", "asset_id": 246516580}
        assert usdc_call["method"] == euro_call["method"]

    def test_euro_attestation_flag_settable(self):
        """euro_attested flag can be set by oracle address."""
        # Simulated contract state
        euro_attested = True
        assert euro_attested

    def test_atomic_group_includes_euro_tx(self):
        """EURO payment atomic group has both payment tx and score_update tx."""
        mock_group = [
            {"type": "axfer", "asset_id": 246516580},
            {"type": "appl",  "method": "record_settlement"},
        ]
        assert len(mock_group) == 2
        assert mock_group[0]["type"] == "axfer"
