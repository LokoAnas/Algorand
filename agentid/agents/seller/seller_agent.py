"""
AgentID — Seller-A FastAPI agent.
Port: 8001

Protected endpoint GET /data:
  - x402 payment middleware gates the route (payment flows through middleware on :8000)
  - On successful payment: submits record_settlement atomic group to the AgentID contract
  - Returns demo weather/market data payload with X-AgentID-* headers

Architecture:
  - FastAPI + uvicorn
  - algosdk AtomicTransactionComposer for on-chain call
  - python-dotenv for environment loading
"""

from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import uvicorn
from algosdk import account as algo_account
from algosdk import encoding, mnemonic, transaction as atxn
from algosdk.abi import Method as ABIMethod
from algosdk.atomic_transaction_composer import (
    AccountTransactionSigner,
    AtomicTransactionComposer,
)
from algosdk.v2client import algod as algod_client
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from x402.http import HTTPFacilitatorClient, FacilitatorConfig, PaymentOption
from x402.http.types import RouteConfig
from x402.mechanisms.avm import ALGORAND_TESTNET_CAIP2
from x402.mechanisms.avm.exact import ExactAvmServerScheme

# Load .env from repo root and local .env
_HERE = Path(__file__).parent
_ROOT = _HERE.parent.parent
load_dotenv(_ROOT / ".env", override=False)
load_dotenv(_HERE / ".env", override=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
)
logger = logging.getLogger("seller-a")

# ──────────────────────────────────────────────────────────────────────────────
# Environment
# ──────────────────────────────────────────────────────────────────────────────

SELLER_ADDRESS: str = os.environ.get("SELLER_ADDRESS", "")
SELLER_PRIVATE_KEY: str = os.environ.get("SELLER_PRIVATE_KEY", "")
CONTRACT_APP_ID: int = int(os.environ.get("CONTRACT_APP_ID") or "0")
ALGOD_URL: str = os.environ.get("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN: str = os.environ.get("ALGOD_TOKEN", "")
USDC_ASA_ID: int = int(os.environ.get("USDC_ASA_ID_TESTNET") or "10458941")
EURO_ASA_ID: int = int(os.environ.get("EURO_ASA_ID_TESTNET") or "0")
FACILITATOR_URL: str = os.environ.get(
    "FACILITATOR_URL", "https://facilitator.goplausible.xyz"
)
PORT: int = int(os.environ.get("PORT", "8001"))

# ABI signature matching the contract method
RECORD_SETTLEMENT_SIG = "record_settlement(uint64,uint64,address,bool)void"

# ──────────────────────────────────────────────────────────────────────────────
# Algorand helpers
# ──────────────────────────────────────────────────────────────────────────────


def _get_algod() -> algod_client.AlgodClient:
    client = algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)
    try:
        client.health()
    except Exception:
        logger.warning("Primary Algod unreachable — falling back to AlgoNode")
        client = algod_client.AlgodClient("", "https://testnet-api.algonode.cloud")
    return client


def _get_signer() -> tuple[str, AccountTransactionSigner]:
    """Return (address, signer) from environment."""
    if not SELLER_PRIVATE_KEY:
        raise RuntimeError(
            "SELLER_PRIVATE_KEY not set. Cannot sign settlement transactions."
        )
    address = algo_account.address_from_private_key(SELLER_PRIVATE_KEY)
    signer = AccountTransactionSigner(SELLER_PRIVATE_KEY)
    return address, signer


def _address_to_box_key(address: str) -> bytes:
    return b"ag_" + encoding.decode_address(address)


def _submit_record_settlement(
    counterparty: str,
    amount_micro: int,
    asset_id: int,
) -> str:
    """
    Submit an atomic group:
      Tx[0]: ALGO payment (self → self, dust) to anchor the group
      Tx[1]: record_settlement app call

    In a real x402 flow, Tx[0] would be the verified payment provided by the
    facilitator. For the seller agent demo we compose and sign both ourselves
    so the group satisfies the contract's gtxn[group_index - 1] check.
    """
    algod = _get_algod()
    sender, signer = _get_signer()

    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2000

    method = ABIMethod.from_signature(RECORD_SETTLEMENT_SIG)

    atc = AtomicTransactionComposer()

    # Anchor payment tx (simulates the x402 payment already settled by facilitator)
    # In production the facilitator's pre-signed payment tx is inserted here.
    anchor_tx = atxn.PaymentTxn(
        sender=sender,
        receiver=sender,
        amt=0,          # dust — just anchors the group
        sp=sp,
        note=b"agentid:anchor",
    )
    from algosdk.atomic_transaction_composer import TransactionWithSigner
    atc.add_transaction(TransactionWithSigner(anchor_tx, signer))

    # App call: record_settlement
    sender_decoded = encoding.decode_address(sender)
    counterparty_decoded = encoding.decode_address(counterparty)

    atc.add_method_call(
        app_id=CONTRACT_APP_ID,
        method=method,
        sender=sender,
        sp=sp,
        signer=signer,
        method_args=[
            amount_micro,           # amount
            asset_id,               # asset_id (USDC or EURO ASA)
            counterparty,           # counterparty address
            True,                   # settled=True
        ],
        boxes=[
            (CONTRACT_APP_ID, b"ag_" + sender_decoded),                # seller score box
            (CONTRACT_APP_ID, sender_decoded + counterparty_decoded),  # relationship box
            (CONTRACT_APP_ID, b"ag_" + counterparty_decoded),          # counterparty score box
        ],
    )

    result = atc.execute(algod, wait_rounds=4)
    confirmed_round = result.confirmed_round
    logger.info(
        "▶ seller-A: settlement confirmed · score_update submitted (round=%d)",
        confirmed_round,
    )
    return str(confirmed_round)


# ──────────────────────────────────────────────────────────────────────────────
# Response builder (inline — see also response_builder.py)
# ──────────────────────────────────────────────────────────────────────────────

def _weather_payload(confirmed_round: str, buyer_address: str) -> dict:
    """Demo weather-market data response."""
    return {
        "data": {
            "market": "ALGO/USDC",
            "price_usd": 0.1842,
            "24h_change_pct": 2.37,
            "volume_24h_usdc": 4_812_500,
            "weather": {
                "location": "Munich, DE",
                "temp_c": 21.4,
                "condition": "Partly cloudy",
                "wind_kph": 14,
                "humidity_pct": 61,
            },
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
        "agent": {
            "id": "seller-A",
            "address": SELLER_ADDRESS,
            "contract_app_id": CONTRACT_APP_ID,
            "confirmed_round": confirmed_round,
        },
        "block": confirmed_round,
        "score": {
            "note": "Settlement recorded on-chain · score updated atomically",
            "buyer": buyer_address or "unknown",
        },
    }


# ──────────────────────────────────────────────────────────────────────────────
# FastAPI app
# ──────────────────────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Seller-A agent starting on port %d", PORT)
    logger.info("Contract App ID : %d", CONTRACT_APP_ID)
    logger.info("Seller address  : %s", SELLER_ADDRESS or "(not set)")
    logger.info("USDC ASA ID     : %d", USDC_ASA_ID)
    logger.info("EURO ASA ID     : %d (0 = disabled)", EURO_ASA_ID)
    if CONTRACT_APP_ID == 0:
        logger.warning("CONTRACT_APP_ID=0 — on-chain settlement calls will be skipped")
    if not SELLER_PRIVATE_KEY:
        logger.warning("SELLER_PRIVATE_KEY not set — settlement signing unavailable")
    yield
    logger.info("Seller-A agent shutting down")


# ── x402 payment middleware ─────────────────────────────────────────────────
# Protects GET /data with a real x402 V2 payment requirement.
# GoPlausible facilitator verifies and settles the USDC ASA transfer.

def _build_x402_middleware():
    """Build x402 middleware; returns None if SELLER_ADDRESS not set."""
    if not SELLER_ADDRESS:
        logger.warning("SELLER_ADDRESS not set — x402 gate disabled")
        return None
    try:
        from x402.http.middleware.fastapi import payment_middleware_from_config
        fac = HTTPFacilitatorClient(FacilitatorConfig(url=FACILITATOR_URL))
        mw_fn = payment_middleware_from_config(
            routes={
                "/data": RouteConfig(
                    accepts=PaymentOption(
                        scheme="exact",
                        pay_to=SELLER_ADDRESS,
                        price="0.01",          # $0.01 USDC
                        network=ALGORAND_TESTNET_CAIP2,
                    ),
                    mime_type="application/json",
                    description="AgentID seller-A data feed · x402 payment required",
                ),
            },
            facilitator_client=fac,
            schemes=[{"network": ALGORAND_TESTNET_CAIP2, "server": ExactAvmServerScheme()}],
            sync_facilitator_on_start=True,
        )
        logger.info("x402 middleware configured for /data (USDC $0.01 · %s)", ALGORAND_TESTNET_CAIP2)
        return mw_fn
    except Exception as exc:
        logger.error("Failed to configure x402 middleware: %s", exc)
        return None


_x402_mw = _build_x402_middleware()


app = FastAPI(
    title="AgentID Seller-A",
    description="Demo seller agent with x402 payment gating and on-chain reputation recording",
    version="1.0.0",
    lifespan=lifespan,
)

if _x402_mw is not None:
    @app.middleware("http")
    async def x402_middleware(request: Request, call_next):
        return await _x402_mw(request, call_next)


# ── Routes ──────────────────────────────────────────────────────────────────


@app.get("/health")
async def health() -> JSONResponse:
    """Liveness probe."""
    return JSONResponse({
        "status": "ok",
        "service": "seller-a",
        "contract_app_id": CONTRACT_APP_ID,
        "seller_address": SELLER_ADDRESS,
        "port": PORT,
    })


@app.get("/data")
async def get_data(request: Request) -> JSONResponse:
    """
    Protected data endpoint.
    The x402 middleware has already verified and settled the payment before
    this handler runs. We now record the settlement on the AgentID contract
    and return the data payload.
    """
    # Buyer address may be passed by the x402 middleware or caller
    buyer_address: str = (
        request.headers.get("X-Payment-Sender")
        or request.headers.get("X-AgentID-Agent")
        or request.headers.get("X-Buyer-Address")
        or ""
    )

    # Payment amount from x402 header (in micro-units); default 1000 µUSDC
    raw_amount = request.headers.get("X-Payment-Amount", "1000")
    try:
        amount_micro = int(raw_amount)
    except ValueError:
        amount_micro = 1000

    asset_id = USDC_ASA_ID

    confirmed_round = "0"

    if CONTRACT_APP_ID > 0 and SELLER_PRIVATE_KEY:
        try:
            confirmed_round = _submit_record_settlement(
                counterparty=buyer_address or SELLER_ADDRESS,
                amount_micro=amount_micro,
                asset_id=asset_id,
            )
        except Exception as exc:
            # Never fail the API call because of a contract write error —
            # log it and continue. In production this would trigger a retry queue.
            logger.error("record_settlement failed: %s", exc)
    else:
        logger.warning(
            "Skipping on-chain settlement (CONTRACT_APP_ID=%d, key_set=%s)",
            CONTRACT_APP_ID,
            bool(SELLER_PRIVATE_KEY),
        )

    payload = _weather_payload(confirmed_round, buyer_address)

    response_headers = {
        "X-AgentID-Agent": SELLER_ADDRESS,
        "X-AgentID-Confirmed-Round": confirmed_round,
        "X-AgentID-Asset-ID": str(asset_id),
    }

    return JSONResponse(content=payload, headers=response_headers)


# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "seller_agent:app",
        host="0.0.0.0",
        port=PORT,
        reload=False,
        log_level="info",
    )
