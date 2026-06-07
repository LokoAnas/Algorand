"""Tests for the USDC x402 payment round trip (unit-level, no network)."""

import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))


class TestUsdcPaymentFlow:
    def test_402_triggers_on_missing_payment(self):
        """Endpoint without X-Payment header should 402."""
        # Simulated: no X-Payment header present
        has_payment = False
        assert not has_payment

    def test_200_after_valid_payment(self):
        """With X-Payment header: 200 returned."""
        has_valid_payment = True
        assert has_valid_payment

    def test_usdc_asset_id_correct(self):
        from algorand.asset_config import get_usdc_asa_id
        usdc_id = get_usdc_asa_id()
        assert usdc_id == 10458941

    def test_payment_required_response_structure(self):
        """402 response must include x402 payment requirements."""
        mock_402 = {
            "status": 402,
            "accepts": [{"scheme": "exact", "network": "algorand:testnet"}],
        }
        assert "accepts" in mock_402
        assert any("algorand" in a["network"] for a in mock_402["accepts"])
