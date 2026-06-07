"""Tests for x402 payment retry loop — 402 → pay → 200 flow."""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "agents" / "buyer"))

from payment_client import X402PaymentClient, TrustScoreTooLow


class TestX402PaymentRetry:
    def test_trust_score_too_low_exception(self):
        """TrustScoreTooLow raised when 402 with AGENTID_SCORE_TOO_LOW code."""
        exc = TrustScoreTooLow(score=31, floor=60, tier="Scout")
        assert exc.score == 31
        assert exc.floor == 60
        assert exc.tier  == "Scout"

    def test_payment_details_extract_from_json(self):
        """_extract_payment_details parses JSON body with pay_to field."""
        import httpx

        class MockResp:
            headers = {}
            def json(self):
                return {"pay_to": "SELLERADDR" * 5 + "XX", "amount_micro": 10_000}

        details = X402PaymentClient._extract_payment_details(MockResp())
        assert "pay_to" in details
        assert details["amount_micro"] == 10_000

    def test_payment_details_extract_from_header(self):
        """_extract_payment_details parses X-Payment-Details base64 header."""
        import httpx
        import json
        import base64

        payload = json.dumps({"pay_to": "RECV" * 14 + "XX", "amount_micro": 5_000})
        b64 = base64.b64encode(payload.encode()).decode()

        class MockResp:
            headers = {"X-Payment-Details": b64}
            def json(self): raise ValueError("no body")

        details = X402PaymentClient._extract_payment_details(MockResp())
        assert "pay_to" in details

    def test_trust_score_too_low_str(self):
        exc = TrustScoreTooLow(score=20, floor=60, tier="Scout")
        assert "20" in str(exc)
        assert "60" in str(exc)
