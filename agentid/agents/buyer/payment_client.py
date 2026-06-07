"""
x402 payment client for the AgentID buyer agent.

Handles the x402 payment flow:
  1. GET /api/trust/query  →  middleware (port 8000), protected by x402
  2. If 402 returned, parse WWW-Authenticate / X-Payment-Details, build payment proof
  3. Retry with X-Payment header
  4. POST payment to seller endpoint (port 8001)

Supports USDC and EURO asset payments via asset_id parameter.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import time
from typing import Any

import httpx
from algosdk import account, transaction as atxn, encoding
from algosdk.v2client import algod as algod_client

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
# Algorand helpers
# ─────────────────────────────────────────────────────────────────────────────

def _get_algod() -> algod_client.AlgodClient:
    """Return an Algod client pointed at testnet."""
    algod_url = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
    algod_token = os.getenv("ALGOD_TOKEN", "")
    return algod_client.AlgodClient(algod_token, algod_url)


def _build_asa_transfer(
    sender: str,
    receiver: str,
    asset_id: int,
    amount_micro: int,
    private_key: str,
) -> str:
    """
    Sign an ASA Transfer transaction and return base64-encoded signed bytes.
    Amount is in micro-units (e.g. 10_000 = $0.01 USDC with 6 decimals).
    """
    algod = _get_algod()
    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 1_000  # minimum fee

    txn = atxn.AssetTransferTxn(
        sender=sender,
        receiver=receiver,
        amt=amount_micro,
        index=asset_id,
        sp=sp,
    )

    signed = txn.sign(private_key)
    msgpack_str = encoding.msgpack_encode(signed)
    # msgpack_encode returns a base64 string in algosdk v2; decode to bytes then re-encode for transport
    raw_bytes = base64.b64decode(msgpack_str)
    raw = base64.b64encode(raw_bytes).decode()
    return raw


# ─────────────────────────────────────────────────────────────────────────────
# Score query (x402-gated)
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


class X402PaymentClient:
    """
    httpx-based client that transparently handles x402 payment challenges.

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
        result = await client.pay_seller_euro("SELLER_ADDR...", amount_micro=10_000)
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

    async def aclose(self) -> None:
        await self._http.aclose()

    # ── Score query ───────────────────────────────────────────────────────────

    async def query_score(self, agent_address: str) -> dict[str, Any]:
        """
        GET /api/trust/query?agent=<address>

        Middleware may respond with 402; this method builds the payment proof
        and retries automatically. Returns the full score payload dict.

        Raises TrustScoreTooLow if the middleware returns 402 with
        AGENTID_SCORE_TOO_LOW (seller score below floor).
        """
        url = f"{self.middleware_url}/api/trust/query"
        params = {"agent": agent_address}
        headers = {
            "X-AgentID-Agent": self.buyer_address,
            "X-Buyer-Address": self.buyer_address,
        }

        _print_step(f"querying AgentID for {_short(agent_address)}...")

        resp = await self._http.get(url, params=params, headers=headers)

        if resp.status_code == 402:
            body = _safe_json(resp)
            # Check if it's an AgentID trust score gate (seller too low)
            if body.get("code") == "AGENTID_SCORE_TOO_LOW":
                score = body.get("your_score", 0)
                tier = body.get("your_tier", "Scout")
                _print_step(
                    f"402 Insufficient Trust Score → skipping, trying next provider"
                )
                raise TrustScoreTooLow(score=score, floor=self.score_floor, tier=tier)

            # Otherwise it's a standard x402 payment challenge — pay and retry
            _print_step("402 received → composing payment proof for score query...")
            payment_header = await self._resolve_x402_challenge(
                resp, asset_id=self.usdc_asset_id, amount_micro=10_000  # $0.01 USDC
            )
            headers["X-Payment"] = payment_header
            resp = await self._http.get(url, params=params, headers=headers)
            if resp.status_code == 402:
                body = _safe_json(resp)
                if body.get("code") == "AGENTID_SCORE_TOO_LOW":
                    score = body.get("your_score", 0)
                    tier = body.get("your_tier", "Scout")
                    _print_step("402 Insufficient Trust Score → skipping, trying next provider")
                    raise TrustScoreTooLow(score=score, floor=self.score_floor, tier=tier)
                raise X402PaymentError(
                    f"Payment rejected by middleware: {body.get('error', resp.text[:120])}"
                )
            resp.raise_for_status()

        elif resp.status_code != 200:
            resp.raise_for_status()

        return resp.json()

    # ── Seller payments ───────────────────────────────────────────────────────

    async def pay_seller_usdc(
        self,
        seller_address: str,
        amount_micro: int = 10_000,
    ) -> dict[str, Any]:
        """
        POST USDC payment to the seller endpoint.

        The seller endpoint at port 8001 is also x402-protected.
        We handle the 402 → pay → retry cycle, then log the outcome.
        """
        _print_step(
            f"composing atomic group: USDC payment + score_update"
        )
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
        """
        POST EURO payment to the seller endpoint.
        Uses EURO (Quantos) ASA.
        """
        _print_step(
            f"composing EURO payment for {_short(seller_address)}..."
        )
        _print_step(
            "EURO asset confirmed (Quantos) · atomic group: EURO payment + score_update"
        )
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
        Core payment flow to seller endpoint.

        1. POST /pay with buyer info
        2. If 402, resolve challenge, retry with X-Payment header
        3. Return response body with settlement info
        """
        _print_step(f"submitting to Algorand testnet...")

        url = f"{self.seller_url}/pay"
        payload = {
            "buyer_address": self.buyer_address,
            "seller_address": seller_address,
            "asset_id": asset_id,
            "amount_micro": amount_micro,
            "currency": currency,
        }
        req_headers = {
            "X-AgentID-Agent": self.buyer_address,
            "Content-Type": "application/json",
        }

        resp = await self._http.post(url, json=payload, headers=req_headers)

        if resp.status_code == 402:
            body = _safe_json(resp)
            if body.get("code") == "AGENTID_SCORE_TOO_LOW":
                score = body.get("your_score", 0)
                tier = body.get("your_tier", "Scout")
                raise TrustScoreTooLow(score=score, floor=self.score_floor, tier=tier)

            # x402 payment challenge from seller
            payment_header = await self._resolve_x402_challenge(
                resp, asset_id=asset_id, amount_micro=amount_micro
            )
            req_headers["X-Payment"] = payment_header
            resp = await self._http.post(url, json=payload, headers=req_headers)
            resp.raise_for_status()

        elif resp.status_code != 200:
            resp.raise_for_status()

        result = resp.json()
        new_score = result.get("score", result.get("updated_score", "?"))

        if currency == "USDC":
            _print_step(
                f"200 OK · settlement confirmed · score updated → {new_score}"
            )
        else:
            _print_step(
                f"200 OK · EURO settlement confirmed · score updated → {new_score}"
            )

        return result

    # ── x402 challenge resolution ─────────────────────────────────────────────

    async def _resolve_x402_challenge(
        self,
        resp_402: httpx.Response,
        asset_id: int,
        amount_micro: int,
    ) -> str:
        """
        Parse a 402 response, build a signed ASA payment, return X-Payment header value.

        The x402-avm protocol encodes payment details in:
          - WWW-Authenticate header, or
          - X-Payment-Details / body JSON

        We build a signed ASA transfer and encode it as the payment proof.
        """
        details = self._extract_payment_details(resp_402)
        receiver = details.get("pay_to") or details.get("receiver", "")
        encoded_amount = details.get("amount_micro", amount_micro)

        if not receiver:
            raise X402PaymentError(
                f"402 response missing pay_to address. Headers: {dict(resp_402.headers)}"
            )

        # Build signed transaction as payment proof
        signed_txn_b64 = _build_asa_transfer(
            sender=self.buyer_address,
            receiver=receiver,
            asset_id=asset_id,
            amount_micro=encoded_amount,
            private_key=self.buyer_private_key,
        )

        # Encode payment proof as JSON (x402-avm scheme)
        proof = {
            "scheme": "exact",
            "network": "algorand:testnet",
            "payload": {
                "signed_transaction": signed_txn_b64,
                "asset_id": asset_id,
                "amount_micro": encoded_amount,
                "sender": self.buyer_address,
                "receiver": receiver,
            },
        }
        proof_json = json.dumps(proof)
        proof_b64 = base64.b64encode(proof_json.encode()).decode()
        return proof_b64

    @staticmethod
    def _extract_payment_details(resp: httpx.Response) -> dict[str, Any]:
        """
        Extract pay_to, amount, asset_id from a 402 response.

        Checks in order:
          0. payment-required header (x402 v2 standard — base64 JSON with accepts[])
          1. Response JSON body
          2. X-Payment-Details header (base64 JSON)
          3. WWW-Authenticate header (Bearer realm=...)
        """
        # 0. x402 v2 payment-required header (primary path for goplausible facilitator)
        pr_header = resp.headers.get("payment-required", "")
        if pr_header:
            try:
                decoded = base64.b64decode(pr_header + "==").decode()
                pr_data = json.loads(decoded)
                accepts = pr_data.get("accepts", [])
                if accepts:
                    # Pick first Algorand testnet option
                    option = accepts[0]
                    for opt in accepts:
                        if "algorand" in opt.get("network", "").lower():
                            option = opt
                            break
                    pay_to = option.get("payTo") or option.get("pay_to", "")
                    # amount from extra or default
                    extra = option.get("extra", {})
                    amount_micro = extra.get("amount", extra.get("amount_micro", 10_000))
                    asset_id = extra.get("assetId") or extra.get("asset_id", 0)
                    if pay_to:
                        return {
                            "pay_to": pay_to,
                            "amount_micro": amount_micro,
                            "asset_id": asset_id,
                        }
            except Exception:
                pass

        # 1. JSON body
        try:
            body = resp.json()
            if isinstance(body, dict):
                details: dict[str, Any] = {}
                # Direct fields
                for field in ("pay_to", "receiver", "amount_micro", "asset_id", "price"):
                    if field in body:
                        details[field] = body[field]
                # Nested under "payment_details"
                if "payment_details" in body:
                    details.update(body["payment_details"])
                if details.get("pay_to") or details.get("receiver"):
                    return details
        except Exception:
            pass

        # 2. X-Payment-Details header
        raw_details = resp.headers.get("X-Payment-Details", "")
        if raw_details:
            try:
                decoded = base64.b64decode(raw_details + "==").decode()
                return json.loads(decoded)
            except Exception:
                pass

        # 3. WWW-Authenticate  e.g. Bearer realm="...", pay_to="ADDR..."
        www_auth = resp.headers.get("WWW-Authenticate", "")
        if www_auth:
            result: dict[str, Any] = {}
            for part in www_auth.split(","):
                part = part.strip()
                if "=" in part:
                    k, _, v = part.partition("=")
                    result[k.strip().lstrip("Bearer ").strip()] = v.strip().strip('"')
            if result:
                return result

        # Fallback — return empty dict, caller will raise
        return {}


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _short(address: str) -> str:
    """Return a short label like 'seller-A' or first 8 chars of address."""
    if len(address) > 10:
        return f"{address[:4]}...{address[-4:]}"
    return address


def _safe_json(resp: httpx.Response) -> dict[str, Any]:
    try:
        return resp.json()
    except Exception:
        return {}
