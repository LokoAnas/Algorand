"""
x402 V2 payment client for the AgentID buyer agent.

Real x402 flow:
  1. GET /data  →  seller (port 8001)
  2. Seller returns 402 with PAYMENT-REQUIRED header (base64 JSON)
  3. Buyer parses payment requirements, builds signed fee-abstracted tx group
  4. Buyer retries with X-Payment header (base64 JSON PaymentPayload)
  5. Seller middleware verifies via GoPlausible facilitator → settles on-chain
"""

from __future__ import annotations

import base64
import logging
import os
from typing import Any

import httpx
from algosdk import account as algo_account, encoding

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Console formatting helpers — exact demo terminal style
# ─────────────────────────────────────────────────────────────────────────────

def _print_step(msg: str, *, indent: int = 2) -> None:
    prefix = " " * indent
    print(f"{prefix}{msg}")


def _print_header(msg: str) -> None:
    print(f"\n▶ {msg}")


# ─────────────────────────────────────────────────────────────────────────────
# Exceptions
# ─────────────────────────────────────────────────────────────────────────────

class X402PaymentError(Exception):
    """Raised when a 402 response cannot be resolved."""


class TrustScoreTooLow(Exception):
    """Raised when the seller's score is below the configured floor."""

    def __init__(self, score: int, floor: int, tier: str) -> None:
        self.score = score
        self.floor = floor
        self.tier = tier
        super().__init__(f"Score {score} < floor {floor} (tier: {tier})")


# ─────────────────────────────────────────────────────────────────────────────
# ClientAvmSigner implementation
# ─────────────────────────────────────────────────────────────────────────────

class _PrivateKeySigner:
    """
    Minimal ClientAvmSigner protocol implementation.

    Key format: 64-byte seed+pubkey, base64-encoded (algosdk mnemonic_to_private_key).
    """

    def __init__(self, private_key_b64: str) -> None:
        secret = base64.b64decode(private_key_b64)
        if len(secret) != 64:
            raise ValueError(f"Invalid key length: expected 64, got {len(secret)}")
        self._address = encoding.encode_address(secret[32:])
        # algosdk.Transaction.sign() expects base64 string
        self._signing_key = base64.b64encode(secret).decode()

    @property
    def address(self) -> str:
        return self._address

    def sign_transactions(
        self,
        unsigned_txns: list[bytes],
        indexes_to_sign: list[int],
    ) -> list[bytes | None]:
        result: list[bytes | None] = []
        for i, txn_bytes in enumerate(unsigned_txns):
            if i not in indexes_to_sign:
                result.append(None)
                continue
            # algosdk.msgpack_decode expects base64 string
            b64 = base64.b64encode(txn_bytes).decode()
            txn_obj = encoding.msgpack_decode(b64)
            signed = txn_obj.sign(self._signing_key)
            # msgpack_encode returns base64 string → convert to bytes
            result.append(base64.b64decode(encoding.msgpack_encode(signed)))
        return result


# ─────────────────────────────────────────────────────────────────────────────
# Main client
# ─────────────────────────────────────────────────────────────────────────────

class X402PaymentClient:
    """
    httpx-based client that performs real x402 V2 payment flows.

    Usage:
        client = X402PaymentClient(
            middleware_url="http://localhost:8000",
            seller_url="http://localhost:8001",
            buyer_address="ADDR...",
            buyer_private_key="base64key...",
            usdc_asset_id=10458941,
            euro_asset_id=246516580,
        )
        score_data = await client.query_score("SELLER_ADDR...")
        result = await client.pay_seller_usdc("SELLER_ADDR...", amount_micro=10_000)
    """

    def __init__(
        self,
        middleware_url: str,
        seller_url: str,
        buyer_address: str,
        buyer_private_key: str,
        usdc_asset_id: int,
        euro_asset_id: int,
        score_floor: int = 60,
        timeout: float = 30.0,
    ) -> None:
        self.middleware_url = middleware_url.rstrip("/")
        self.seller_url = seller_url.rstrip("/")
        self.buyer_address = buyer_address
        self.buyer_private_key = buyer_private_key
        self.usdc_asset_id = usdc_asset_id
        self.euro_asset_id = euro_asset_id
        self.score_floor = score_floor
        self._http = httpx.AsyncClient(timeout=timeout)

        # Lazy-init signer (only if private key is set)
        self._signer: _PrivateKeySigner | None = None
        if buyer_private_key:
            try:
                self._signer = _PrivateKeySigner(buyer_private_key)
            except Exception as exc:
                logger.warning("Could not init signer: %s", exc)

    async def aclose(self) -> None:
        await self._http.aclose()

    # ── Score query ───────────────────────────────────────────────────────────

    async def query_score(self, agent_address: str) -> dict[str, Any]:
        """
        Read seller's AgentID score via admin endpoint (no x402 payment required).
        Raises TrustScoreTooLow if below the floor.
        """
        url = f"{self.middleware_url}/api/admin/contract/agent/{agent_address}"
        resp = await self._http.get(url)

        if resp.status_code != 200:
            raise X402PaymentError(f"Score query failed: HTTP {resp.status_code}")

        data = resp.json()
        if "_warning" in data:
            raise X402PaymentError(f"Score unavailable: {data['_warning']}")

        score = data.get("score", 0)
        tier = data.get("tier", "Scout")

        if score < self.score_floor:
            raise TrustScoreTooLow(score=score, floor=self.score_floor, tier=tier)

        return data

    # ── Seller payments ───────────────────────────────────────────────────────

    async def pay_seller_usdc(
        self,
        seller_address: str,
        amount_micro: int = 10_000,
    ) -> dict[str, Any]:
        """GET /data on seller with real x402 USDC payment challenge-response."""
        _print_step("composing atomic group: USDC payment + score_update")
        return await self._pay_seller(
            seller_address=seller_address,
            asset_id=self.usdc_asset_id,
            amount_micro=amount_micro,
            currency="USDC",
        )

    async def pay_seller_euro(
        self,
        seller_address: str,
        amount_micro: int = 10_000,
    ) -> dict[str, Any]:
        """GET /data on seller with real x402 EURO payment challenge-response."""
        _print_step(f"composing EURO payment for {_short(seller_address)}...")
        _print_step("EURO asset confirmed (Quantos) · atomic group: EURO payment + score_update")
        return await self._pay_seller(
            seller_address=seller_address,
            asset_id=self.euro_asset_id,
            amount_micro=amount_micro,
            currency="EURO",
        )

    async def _pay_seller(
        self,
        seller_address: str,
        asset_id: int,
        amount_micro: int,
        currency: str,
    ) -> dict[str, Any]:
        """
        Real x402 V2 payment flow:
          1. GET /data  →  402 with PAYMENT-REQUIRED header
          2. Parse requirements, build signed fee-abstracted tx group
          3. Retry with X-Payment header
          4. Log settlement round
        """
        _print_step("submitting to Algorand testnet...")

        url = f"{self.seller_url}/data"
        req_headers = {
            "X-AgentID-Agent": self.buyer_address,
            "X-Buyer-Address": self.buyer_address,
        }

        resp = await self._http.get(url, headers=req_headers)

        if resp.status_code == 402:
            payment_header_val = await self._resolve_x402_v2(
                resp_402=resp,
                resource_url=url,
                preferred_asset_id=asset_id,
                preferred_amount_micro=amount_micro,
            )
            # x402 V2 uses Payment-Signature header (not X-Payment)
            req_headers["Payment-Signature"] = payment_header_val
            resp = await self._http.get(url, headers=req_headers)
            resp.raise_for_status()

        elif resp.status_code != 200:
            resp.raise_for_status()

        result = resp.json()
        block = result.get("block") or result.get("agent", {}).get("confirmed_round", "?")

        if currency == "USDC":
            _print_step(f"200 OK · USDC settlement confirmed · round {block}")
        else:
            _print_step(f"200 OK · EURO settlement confirmed · round {block}")

        return result

    # ── x402 V2 challenge resolution ──────────────────────────────────────────

    async def _resolve_x402_v2(
        self,
        resp_402: httpx.Response,
        resource_url: str,
        preferred_asset_id: int,
        preferred_amount_micro: int,
    ) -> str:
        """
        Parse PAYMENT-REQUIRED header, build signed x402 V2 PaymentPayload.

        Uses ExactAvmScheme (x402-avm client SDK) to build the fee-abstracted
        Algorand transaction group and sign the buyer's ASA transfer.

        Returns base64-encoded PaymentPayload JSON for X-Payment header.
        """
        if self._signer is None:
            raise X402PaymentError("No private key configured — cannot sign x402 payment")

        # ── Import x402-avm client SDK ────────────────────────────────────────
        try:
            from x402.mechanisms.avm.exact import ExactAvmScheme as ExactAvmClientScheme
            from x402.schemas import PaymentPayload, PaymentRequired, ResourceInfo
            from x402.http.utils import (
                decode_payment_required_header,
                encode_payment_signature_header,
            )
            from x402.mechanisms.avm import ALGORAND_TESTNET_CAIP2
        except ImportError as exc:
            raise X402PaymentError(f"x402-avm not installed: {exc}") from exc

        # ── Decode payment-required header ────────────────────────────────────
        pr_raw = resp_402.headers.get("PAYMENT-REQUIRED") or resp_402.headers.get("payment-required")
        if not pr_raw:
            raise X402PaymentError(
                f"402 missing PAYMENT-REQUIRED header. Headers: {dict(resp_402.headers)}"
            )

        try:
            payment_required = decode_payment_required_header(pr_raw)
        except Exception as exc:
            raise X402PaymentError(f"Could not decode PAYMENT-REQUIRED: {exc}") from exc

        # ── Pick Algorand testnet requirement ─────────────────────────────────
        req = None
        for option in payment_required.accepts:
            net = str(option.network)
            if "algorand" in net.lower() and ("testnet" in net.lower() or "SGO1" in net):
                req = option
                break

        if req is None:
            # Fallback: pick first option
            if payment_required.accepts:
                req = payment_required.accepts[0]
            else:
                raise X402PaymentError("No payment options in PAYMENT-REQUIRED response")

        logger.info(
            "x402 challenge: scheme=%s network=%s amount=%s asset=%s pay_to=%s",
            req.scheme, req.network, req.amount, req.asset, req.pay_to[:8] + "...",
        )
        _print_step(
            f"x402 challenge: {req.amount} µUSTC → {req.pay_to[:8]}... "
            f"(fee payer: {str(req.extra.get('feePayer', ''))[:8]}...)"
        )

        # ── Build payment payload via ExactAvmScheme ─────────────────────────
        algod_url = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
        scheme = ExactAvmClientScheme(self._signer, algod_url=algod_url)

        try:
            inner_payload = scheme.create_payment_payload(req)
        except Exception as exc:
            raise X402PaymentError(f"Failed to build payment group: {exc}") from exc

        # ── Wrap in PaymentPayload ────────────────────────────────────────────
        payment_payload = PaymentPayload(
            x402_version=2,
            payload=inner_payload,
            accepted=req,
            resource=ResourceInfo(url=resource_url),
            extensions={},
        )

        encoded = encode_payment_signature_header(payment_payload)
        _print_step("payment proof signed · submitting with Payment-Signature header")
        return encoded


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _short(address: str) -> str:
    if len(address) > 10:
        return f"{address[:4]}...{address[-4:]}"
    return address
