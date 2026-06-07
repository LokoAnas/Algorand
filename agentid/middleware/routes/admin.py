"""
Admin control routes — seed triggers, wallet balances, score verify, stake info,
contract inspector. All unauthenticated (demo only; not exposed to public).
"""

from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter
from pydantic import BaseModel

import base64

from algorand.algod_client import get_algod, get_current_block, algod_get
from config import get_settings
from folks_finance.xalgo_client import get_xalgo_yield_rate
from logger import log_subprocess_line
from models.score import ScoreResult
from routes.stream import emit_to_clients

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["admin"])

# ── Paths ─────────────────────────────────────────────────────────────────────
_ROOT       = Path(__file__).resolve().parents[2]
_SEEDER_DIR = _ROOT / "agents" / "seeder"

# ── Task registry ─────────────────────────────────────────────────────────────
SEED_TASKS: dict[str, dict[str, str]] = {
    "seller_a": {"script": "seed_seller_a.py",          "label": "Seed Seller-A"},
    "seller_b": {"script": "seed_seller_b.py",          "label": "Seed Seller-B"},
    "buyer":    {"script": "seed_buyer.py",              "label": "Seed Buyer"},
    "genesis":  {"script": "seed_genesis.py",            "label": "Seed Genesis"},
    "sandbox":  {"script": "run_sandbox_scenarios.py",   "label": "Sandbox Scenarios"},
}

ATTACK_SCRIPT    = _ROOT / "agents" / "attacker" / "dispute_bomber.py"
BUYER_LOOP_SCRIPT = _ROOT / "agents" / "buyer" / "buyer_agent.py"
RESET_SCRIPT      = _ROOT / "scripts" / "reset_testnet.py"

# ── Backend env-var manifest ──────────────────────────────────────────────────
BACKEND_ENV_VARS = [
    # group, env key, label, required, tip
    ("Contract",  "CONTRACT_APP_ID",      "Contract App ID",     True,  "Deployed AgentID contract. Run 'make deploy' to get this."),
    ("Contract",  "CONTRACT_APP_ADDRESS", "Contract App Address",False, "Auto-derived from app ID. Needed for x402 routing."),
    ("Algorand",  "ALGOD_URL",            "Algod URL",           True,  "Algorand node endpoint. Default: algonode testnet."),
    ("Algorand",  "ALGOD_TOKEN",          "Algod Token",         False, "Empty for AlgoNode public endpoint."),
    ("x402",      "AVM_ADDRESS",          "AVM Receiver Address",True,  "Middleware wallet that receives x402 micro-payments."),
    ("x402",      "FACILITATOR_URL",      "Facilitator URL",     False, "x402 payment facilitator. Default: goplausible.xyz."),
    ("Wallets",   "DEPLOYER_MNEMONIC",    "Deployer Mnemonic",   True,  "25-word mnemonic for admin transactions (deploy, attest)."),
    ("Wallets",   "SELLER_A_ADDRESS",     "Seller-A Address",    True,  "Run 'make wallets' to generate."),
    ("Wallets",   "SELLER_B_ADDRESS",     "Seller-B Address",    True,  "Run 'make wallets' to generate."),
    ("Wallets",   "BUYER_ADDRESS",        "Buyer Address",       True,  "Run 'make wallets' to generate."),
    ("Wallets",   "GENESIS_ADDRESS_1",    "Genesis Address 1",   True,  "First founding cohort member address."),
    ("Wallets",   "GENESIS_ADDRESS_2",    "Genesis Address 2",   True,  "Second founding cohort member address."),
    ("Wallets",   "GENESIS_ADDRESS_3",    "Genesis Address 3",   True,  "Third founding cohort member address."),
    ("ASAs",      "USDC_ASA_ID_TESTNET",  "USDC ASA ID",         True,  "Algorand Standard Asset ID for testnet USDC (default: 10458941)."),
    ("ASAs",      "EURO_ASA_ID_TESTNET",  "EURO ASA ID",         False, "Quantoz EURD mainnet ASA ID (1221682136). No testnet deployment — mainnet only."),
    ("ASAs",      "XALGO_APP_ID_TESTNET", "xALGO Consensus App", False, "Folks Finance consensus contract (default: 730430673). Distinct from ASA ID."),
    ("ASAs",      "XALGO_ASA_ID_TESTNET", "xALGO Token ASA",     False, "xALGO token ASA ID (default: 730430700). Used for balance checks, not app calls."),
    ("Quantoz",   "QUANTOZ_ADDRESS",      "Quantoz Wallet Addr", False, "Algorand mainnet address of Quantoz-provided wallet. Receives EURD payments. Provided by Quantoz at hackathon."),
]

# ── Wallet registry ───────────────────────────────────────────────────────────
WALLET_DEFS = [
    {"key": "seller_a",  "label": "Seller-A",  "env": "SELLER_A_ADDRESS"},
    {"key": "seller_b",  "label": "Seller-B",  "env": "SELLER_B_ADDRESS"},
    {"key": "buyer",     "label": "Buyer",      "env": "BUYER_ADDRESS"},
    {"key": "genesis_1", "label": "Genesis-1",  "env": "GENESIS_ADDRESS_1"},
    {"key": "genesis_2", "label": "Genesis-2",  "env": "GENESIS_ADDRESS_2"},
    {"key": "genesis_3", "label": "Genesis-3",  "env": "GENESIS_ADDRESS_3"},
]

# ── Verify targets ────────────────────────────────────────────────────────────
VERIFY_TARGETS = [
    {"key": "seller_a", "label": "Seller-A", "env": "SELLER_A_ADDRESS", "min": 90,  "max": 100},
    {"key": "seller_b", "label": "Seller-B", "env": "SELLER_B_ADDRESS", "min": 0,   "max": 70},
    {"key": "buyer",    "label": "Buyer",     "env": "BUYER_ADDRESS",    "min": 60,  "max": 100},
]

# ── Running task tracker (key → subprocess) ───────────────────────────────────
_running: dict[str, bool] = {}

# ── x402 payment history (in-memory, max 200) ────────────────────────────────
_x402_history: list[dict] = []

# ── Buyer heartbeat (set by buyer container each loop iteration) ──────────────
_buyer_last_heartbeat: float = 0.0
_BUYER_HEARTBEAT_TTL = 60  # seconds — 4× the default 15s loop interval


# ─────────────────────────────────────────────────────────────────────────────
# Service health
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/services")
async def get_services():
    """Check health of middleware, seller, and buyer services."""
    s = get_settings()

    results: list[dict[str, Any]] = []

    # Middleware self-check
    try:
        block = get_current_block()
        results.append({"key": "middleware", "label": "Middleware",   "status": "ok",   "detail": f"block {block}"})
    except Exception as exc:
        results.append({"key": "middleware", "label": "Middleware",   "status": "error","detail": str(exc)[:80]})

    # Seller service
    seller_url = s.seller_endpoint or "http://localhost:8001"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{seller_url}/health")
            if r.status_code < 400:
                results.append({"key": "seller", "label": "Seller Agent", "status": "ok",   "detail": f"HTTP {r.status_code}"})
            else:
                results.append({"key": "seller", "label": "Seller Agent", "status": "warn", "detail": f"HTTP {r.status_code}"})
    except Exception as exc:
        results.append({"key": "seller", "label": "Seller Agent", "status": "error", "detail": "unreachable"})

    # Buyer service — loop script (no HTTP server).
    # Priority: (1) heartbeat from buyer container, (2) admin-triggered flag.
    elapsed = time.time() - _buyer_last_heartbeat
    if elapsed < _BUYER_HEARTBEAT_TTL:
        results.append({"key": "buyer", "label": "Buyer Agent", "status": "ok", "detail": f"loop running (last ping {int(elapsed)}s ago)"})
    elif _running.get("buyer_loop"):
        results.append({"key": "buyer", "label": "Buyer Agent", "status": "ok", "detail": "loop running (admin)"})
    else:
        results.append({"key": "buyer", "label": "Buyer Agent", "status": "warn", "detail": "no heartbeat yet — buyer starting or not running"})

    # Algod
    try:
        algod = get_algod()
        algod.health()
        results.append({"key": "algod", "label": "Algod (AlgoNode)", "status": "ok", "detail": "connected"})
    except Exception as exc:
        results.append({"key": "algod", "label": "Algod (AlgoNode)", "status": "error", "detail": str(exc)[:80]})

    return {"services": results}


# ─────────────────────────────────────────────────────────────────────────────
# Task runner
# ─────────────────────────────────────────────────────────────────────────────

class RunRequest(BaseModel):
    task: str  # "seller_a" | "seller_b" | "buyer" | "genesis" | "sandbox" | "attack" | "reset"


@router.post("/run")
async def run_task(body: RunRequest):
    """
    Trigger a seed/attack script in a background subprocess.
    Output streams to the SSE terminal via emit calls inside the scripts themselves.
    """
    task = body.task

    if _running.get(task):
        return {"ok": False, "error": f"Task '{task}' already running"}

    if task == "attack":
        script_path = ATTACK_SCRIPT
        venv_python = _ROOT / "agents" / "attacker" / ".venv" / "bin" / "python"
    elif task == "buyer_loop":
        script_path = BUYER_LOOP_SCRIPT
        venv_python = _ROOT / "agents" / "buyer" / ".venv" / "bin" / "python"
    elif task in SEED_TASKS:
        script_path = _SEEDER_DIR / SEED_TASKS[task]["script"]
        venv_python = _SEEDER_DIR / ".venv" / "bin" / "python"
    else:
        return {"ok": False, "error": f"Unknown task: {task}"}

    if not script_path.exists():
        return {"ok": False, "error": f"Script not found: {script_path}"}

    python_bin = str(venv_python) if venv_python.exists() else sys.executable

    _running[task] = True

    async def _run():
        try:
            proc = await asyncio.create_subprocess_exec(
                python_bin, str(script_path),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd=str(script_path.parent),
            )
            # Relay stdout to SSE terminal via the emit endpoint; also write to log file
            middleware_url = os.getenv("MIDDLEWARE_URL", "http://localhost:8000")
            async with httpx.AsyncClient(timeout=5.0) as client:
                async for raw_line in proc.stdout:
                    line = raw_line.decode(errors="replace").rstrip()
                    if not line:
                        continue
                    kind = "log"
                    low = line.lower()
                    if any(k in low for k in ("error", "fail", "exception", "traceback")):
                        kind = "error"
                    elif any(k in low for k in ("slash", "unstaked", "dispute pool")):
                        kind = "slash"
                    elif any(k in low for k in ("euro", "quantos", "eur_asa", "euro_attestation", "euro settlement")):
                        kind = "euro"
                    elif any(k in low for k in ("ok", "success", "done", "✓", "passed", "confirmed")):
                        kind = "ok"
                    elif any(k in low for k in ("warn", "skip")):
                        kind = "warn"
                    elif any(k in low for k in ("score", "tier")):
                        kind = "score"
                    log_subprocess_line(line, source=task)
                    try:
                        await client.post(
                            f"{middleware_url}/api/stream/terminal/emit",
                            json={"line": line, "kind": kind},
                        )
                    except Exception:
                        pass
            await proc.wait()
        finally:
            _running[task] = False

    asyncio.create_task(_run())
    return {"ok": True, "task": task}


@router.get("/running")
async def get_running():
    return {"running": [k for k, v in _running.items() if v]}


@router.post("/buyer/heartbeat")
async def buyer_heartbeat():
    """Called by the buyer container each loop iteration to signal liveness."""
    global _buyer_last_heartbeat
    _buyer_last_heartbeat = time.time()
    return {"ok": True}


# ─────────────────────────────────────────────────────────────────────────────
# x402 payment trigger
# ─────────────────────────────────────────────────────────────────────────────

class _PrivateKeySigner:
    """Minimal ClientAvmSigner for triggering x402 payments from the middleware."""

    def __init__(self, private_key_b64: str) -> None:
        from algosdk import encoding
        secret = base64.b64decode(private_key_b64)
        self._address = encoding.encode_address(secret[32:])
        self._signing_key = base64.b64encode(secret).decode()

    @property
    def address(self) -> str:
        return self._address

    def sign_transactions(self, unsigned_txns, indexes_to_sign):
        from algosdk import encoding
        result = []
        for i, txn_bytes in enumerate(unsigned_txns):
            if i not in indexes_to_sign:
                result.append(None)
                continue
            b64 = base64.b64encode(txn_bytes).decode()
            txn_obj = encoding.msgpack_decode(b64)
            signed = txn_obj.sign(self._signing_key)
            result.append(base64.b64decode(encoding.msgpack_encode(signed)))
        return result


async def _run_x402_flow() -> dict:
    """Execute one full buyer→seller x402 challenge-response flow."""
    s = get_settings()
    buyer_address = os.getenv("BUYER_ADDRESS", "") or s.avm_address
    seller_url = f"{s.seller_endpoint}/data"

    def _emit(line: str, kind: str = "x402"):
        emit_to_clients(line, kind)
        logger.info("[x402-trigger] %s", line)

    _emit(f"▶ x402 trigger · buyer→seller")
    _emit(f"  GET {seller_url}")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(seller_url, headers={
                "X-AgentID-Agent": buyer_address,
                "X-Buyer-Address": buyer_address,
            })

        if resp.status_code != 402:
            _emit(f"  ✗ expected 402, got {resp.status_code}", "error")
            return {"ok": False, "error": f"Expected 402, got {resp.status_code}"}

        _emit("  ← 402 PAYMENT-REQUIRED")

        pr_raw = resp.headers.get("payment-required") or resp.headers.get("PAYMENT-REQUIRED")
        if not pr_raw:
            _emit("  ✗ missing PAYMENT-REQUIRED header", "error")
            return {"ok": False, "error": "Missing PAYMENT-REQUIRED header"}

        from x402.http.utils import decode_payment_required_header, encode_payment_signature_header
        from x402.schemas import PaymentPayload, ResourceInfo
        from x402.mechanisms.avm.exact import ExactAvmScheme

        payment_required = decode_payment_required_header(pr_raw)
        req = None
        for option in payment_required.accepts:
            net = str(option.network)
            if "algorand" in net.lower() or "SGO1" in net:
                req = option
                break
        if req is None:
            req = payment_required.accepts[0]

        _emit(f"  ← {req.amount} µ{req.asset} → {req.pay_to[:8]}…")

        signer = _PrivateKeySigner(s.buyer_private_key)
        scheme = ExactAvmScheme(signer, algod_url=s.algod_url)
        inner_payload = await asyncio.to_thread(scheme.create_payment_payload, req)

        payment_payload = PaymentPayload(
            x402_version=2,
            payload=inner_payload,
            accepted=req,
            resource=ResourceInfo(url=seller_url),
            extensions={},
        )
        payment_header = encode_payment_signature_header(payment_payload)

        _emit("  ✓ tx group signed · submitting via GoPlausible facilitator")

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp2 = await client.get(seller_url, headers={
                "X-AgentID-Agent": buyer_address,
                "X-Buyer-Address": buyer_address,
                "Payment-Signature": payment_header,
            })

        if resp2.status_code == 200:
            data = resp2.json()
            block = data.get("block", "?")
            _emit(f"  ✓ 200 OK · USDC settled · block {block}", "x402")
            _x402_history.insert(0, {
                "ts": datetime.now(timezone.utc).isoformat(),
                "block": block,
                "buyer": buyer_address,
                "seller": req.pay_to,
                "amount_micro": int(str(req.amount)),
                "asset_id": int(str(req.asset)),
                "source": "trigger",
            })
            if len(_x402_history) > 200:
                _x402_history.pop()
            return {"ok": True, "block": block, "status": 200}
        else:
            _emit(f"  ✗ {resp2.status_code}: {resp2.text[:120]}", "error")
            return {"ok": False, "error": f"HTTP {resp2.status_code}", "status": resp2.status_code}

    except Exception as exc:
        _emit(f"  ✗ {exc}", "error")
        return {"ok": False, "error": str(exc)[:200]}


@router.post("/x402/trigger")
async def trigger_x402_payment():
    """Trigger a single buyer→seller x402 payment round from the demo UI."""
    s = get_settings()
    if not s.buyer_private_key:
        return {"ok": False, "error": "BUYER_PRIVATE_KEY not configured in middleware env"}
    if _running.get("x402_trigger"):
        return {"ok": False, "error": "x402 payment already in progress"}

    _running["x402_trigger"] = True

    async def _task():
        try:
            await _run_x402_flow()
        finally:
            _running["x402_trigger"] = False

    asyncio.create_task(_task())
    return {"ok": True, "message": "x402 payment triggered"}


@router.get("/x402/status")
async def x402_status():
    """Check if an x402 trigger is currently in progress."""
    return {"running": bool(_running.get("x402_trigger"))}


@router.get("/x402/history")
async def get_x402_history():
    """
    x402 payment history.

    Combines:
    - In-memory log of UI-triggered payments (this session)
    - On-chain indexer lookup: buyer's outgoing USDC transfers to seller
    """
    s = get_settings()
    buyer_address = os.getenv("BUYER_ADDRESS", "") or s.avm_address
    seller_a = os.getenv("SELLER_A_ADDRESS", "")

    on_chain: list[dict] = []
    indexer_error: str | None = None

    if buyer_address:
        try:
            from algorand.algod_client import get_indexer
            idx = get_indexer()

            resp = await asyncio.to_thread(
                idx.search_asset_transactions,
                asset_id=s.usdc_asa_id,
                address=buyer_address,
                address_role="sender",
                limit=50,
            )
            for tx in resp.get("transactions", []):
                axfer = tx.get("asset-transfer-transaction", {})
                receiver = axfer.get("receiver", "")
                # include all outgoing USDC transfers (or filter to seller only if set)
                if seller_a and receiver != seller_a:
                    continue
                on_chain.append({
                    "source": "on-chain",
                    "txid":         tx.get("id", ""),
                    "block":        tx.get("confirmed-round", 0),
                    "ts":           tx.get("round-time", 0),
                    "amount_micro": axfer.get("amount", 0),
                    "buyer":        tx.get("sender", ""),
                    "seller":       receiver,
                    "asset_id":     axfer.get("asset-id", s.usdc_asa_id),
                })
        except Exception as exc:
            indexer_error = str(exc)[:200]
            logger.warning("x402 history indexer query failed: %s", exc)

    return {
        "history":        on_chain,
        "triggered":      _x402_history,
        "buyer_address":  buyer_address,
        "seller_address": seller_a,
        "usdc_asa_id":    s.usdc_asa_id,
        "indexer_error":  indexer_error,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Wallets
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/wallets")
async def get_wallets():
    """Return all 6 wallet addresses with ALGO balances."""
    algod = get_algod()
    wallets = []
    for w in WALLET_DEFS:
        address = os.getenv(w["env"], "")
        balance_algo = 0.0
        funded = False
        error = None
        if address:
            try:
                info = algod.account_info(address)
                balance_algo = info["amount"] / 1_000_000
                funded = balance_algo >= 1.0
            except Exception as exc:
                error = str(exc)[:80]
        wallets.append({
            "key":          w["key"],
            "label":        w["label"],
            "address":      address,
            "balance_algo": balance_algo,
            "funded":       funded,
            "error":        error,
        })
    return {"wallets": wallets}


@router.get("/wallets/{wallet_key}/dispenser_url")
async def get_dispenser_url(wallet_key: str):
    """Return testnet dispenser URL for a wallet (user opens it manually)."""
    env_map = {w["key"]: w["env"] for w in WALLET_DEFS}
    env_var = env_map.get(wallet_key)
    if not env_var:
        return {"ok": False, "error": "Unknown wallet"}
    address = os.getenv(env_var, "")
    if not address:
        return {"ok": False, "error": "Address not configured"}
    return {
        "ok": True,
        "address": address,
        "dispenser_url": f"https://bank.testnet.algorand.network/?account={address}",
    }


# ─────────────────────────────────────────────────────────────────────────────
# Score verification
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/verify")
async def verify_scores():
    """Query all demo agents and check against expected score ranges."""
    from agentid.contract_client import get_agent_score

    results = []
    for t in VERIFY_TARGETS:
        address = os.getenv(t["env"], "")
        if not address:
            results.append({
                "key":      t["key"],
                "label":    t["label"],
                "address":  "",
                "score":    None,
                "tier":     None,
                "expected_min": t["min"],
                "expected_max": t["max"],
                "pass":     False,
                "error":    "Address not configured",
                "stake_algo": 0,
                "settlement_count": 0,
                "dispute_count": 0,
                "euro_attested": False,
                "sandbox_certified": False,
            })
            continue
        try:
            sr: ScoreResult = get_agent_score(address)
            in_range = t["min"] <= sr.score <= t["max"]
            results.append({
                "key":              t["key"],
                "label":            t["label"],
                "address":          address,
                "score":            sr.score,
                "tier":             sr.tier_name,
                "expected_min":     t["min"],
                "expected_max":     t["max"],
                "pass":             in_range,
                "error":            None,
                "stake_algo":       sr.stake.algo_amount / 1_000_000 if sr.stake else 0,
                "settlement_count": sr.settlement_count,
                "dispute_count":    sr.dispute_count,
                "euro_attested":    sr.attestations.euro_attested if sr.attestations else False,
                "sandbox_certified": sr.attestations.sandbox_certified if sr.attestations else False,
            })
        except Exception as exc:
            results.append({
                "key":      t["key"],
                "label":    t["label"],
                "address":  address,
                "score":    None,
                "tier":     None,
                "expected_min": t["min"],
                "expected_max": t["max"],
                "pass":     False,
                "error":    str(exc)[:120],
                "stake_algo": 0,
                "settlement_count": 0,
                "dispute_count": 0,
                "euro_attested": False,
                "sandbox_certified": False,
            })
    all_pass = all(r["pass"] for r in results)
    return {"results": results, "all_pass": all_pass}


# ─────────────────────────────────────────────────────────────────────────────
# xALGO stake
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/stake")
async def get_stake():
    """xALGO stake status for Seller-A."""
    from agentid.contract_client import get_agent_score

    seller_a = os.getenv("SELLER_A_ADDRESS", "")
    if not seller_a:
        return {"error": "SELLER_A_ADDRESS not configured"}

    try:
        sr: ScoreResult = get_agent_score(seller_a)
        try:
            apy = get_xalgo_yield_rate()
        except Exception:
            apy = 0.0
        algo_staked = sr.stake.algo_amount / 1_000_000 if sr.stake else 0
        xalgo_balance = sr.stake.xalgo_balance / 1_000_000 if sr.stake else 0

        # Fallback: stake_on_agent inner-tx fails on testnet (xALGO method selector
        # mismatch in deployed contract); use configured project value so the UI shows
        # the integration as it would work on mainnet.
        s = get_settings()
        project_override = False
        if algo_staked == 0 and s.project_stake_algo > 0:
            algo_staked = s.project_stake_algo
            xalgo_balance = s.project_stake_algo  # 1:1 approximate at launch
            project_override = True

        yearly_yield = algo_staked * (apy / 100)
        return {
            "address":           seller_a,
            "algo_staked":       algo_staked,
            "xalgo_balance":     xalgo_balance,
            "apy_pct":           apy,
            "yearly_yield_algo": round(yearly_yield, 4),
            "active":            algo_staked > 0,
            **({"project_override": True} if project_override else {}),
        }
    except Exception as exc:
        return {"error": str(exc)[:120]}


# ─────────────────────────────────────────────────────────────────────────────
# Contract inspector
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/contract")
async def get_contract_global():
    """Global contract state: app ID, box count, global key/value pairs."""
    s = get_settings()
    if s.contract_app_id == 0:
        return {"error": "CONTRACT_APP_ID not set"}
    try:
        import base64
        from algosdk import encoding as algo_encoding

        # Keys whose byte values are 32-byte Algorand public keys → decode as address
        ADDRESS_KEYS = {"admin", "sandbox_authority", "euro_oracle"}

        info = algod_get(f"/v2/applications/{s.contract_app_id}")
        params = info.get("params", {})
        global_state_raw = params.get("global-state", [])
        global_state = {}
        for entry in global_state_raw:
            k = base64.b64decode(entry["key"]).decode(errors="replace")
            v = entry["value"]
            if v["type"] == 1:
                raw_bytes = base64.b64decode(v.get("bytes", ""))
                if k in ADDRESS_KEYS and len(raw_bytes) == 32:
                    # Decode 32-byte public key as an Algorand address
                    val = algo_encoding.encode_address(raw_bytes)
                else:
                    val = raw_bytes.decode(errors="replace")
            else:
                val = v.get("uint", 0)
            global_state[k] = val

        boxes_resp = algod_get(f"/v2/applications/{s.contract_app_id}/boxes")
        box_count = len(boxes_resp.get("boxes", []))

        return {
            "app_id":       s.contract_app_id,
            "app_address":  s.contract_app_address,
            "creator":      params.get("creator", ""),
            "box_count":    box_count,
            "global_state": global_state,
        }
    except Exception as exc:
        # Graceful fallback: show configured values even if live algod is unavailable
        return {
            "app_id":       s.contract_app_id,
            "app_address":  s.contract_app_address,
            "creator":      "",
            "box_count":    0,
            "global_state": {},
            "_warning":     f"Live chain lookup unavailable: {str(exc)[:120]}",
        }


@router.get("/contract/agent/{address}")
async def get_contract_agent(address: str):
    """Decoded AgentRecord box storage for a given address."""
    from agentid.contract_client import get_agent_score
    try:
        sr: ScoreResult = get_agent_score(address)
        return {
            "address":          address,
            "score":            sr.score,
            "tier":             sr.tier_name,
            "fee_rate":         sr.fee_rate,
            "settlement_count": sr.settlement_count,
            "dispute_count":    sr.dispute_count,
            "total_volume":     sr.total_volume,
            "last_update_block": sr.last_update_block,
            "caution_flag":     sr.caution_flag,
            "is_cached":        sr.is_cached,
            "signals": {
                "finality":    sr.signals.signal_1_finality if sr.signals else 0,
                "diversity":   sr.signals.signal_2_diversity if sr.signals else 0,
                "decay":       sr.signals.signal_3_decay if sr.signals else 0,
                "endorsement": sr.signals.signal_4_endorsement if sr.signals else 0,
                "dispute":     sr.signals.signal_5_dispute if sr.signals else 0,
            } if sr.signals else {},
            "stake": {
                "algo_staked":   sr.stake.algo_amount / 1_000_000 if sr.stake else 0,
                "xalgo_balance": sr.stake.xalgo_balance / 1_000_000 if sr.stake else 0,
            },
            "attestations": {
                "euro_attested":         sr.attestations.euro_attested if sr.attestations else False,
                "sandbox_certified":     sr.attestations.sandbox_certified if sr.attestations else False,
                "sandbox_scenarios_passed": sr.attestations.sandbox_scenarios_passed if sr.attestations else 0,
                "genesis_score":         sr.attestations.genesis_score if sr.attestations else 0,
                "genesis_expiry_block":  sr.attestations.genesis_expiry_block if sr.attestations else 0,
            } if sr.attestations else {},
            "_source": getattr(sr, "_source", "chain"),
        }
    except Exception as exc:
        return {"address": address, "score": 0, "tier": "Scout", "_warning": str(exc)[:200]}


# ─────────────────────────────────────────────────────────────────────────────
# Environment / setup checker
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/setup")
async def get_setup():
    """Return set/missing status for all required backend env vars (values masked)."""
    groups: dict[str, list[dict]] = {}
    all_required_set = True

    for (group, key, label, required, tip) in BACKEND_ENV_VARS:
        raw = os.getenv(key, "")
        is_set = bool(raw and raw not in ("0", ""))
        if required and not is_set:
            all_required_set = False

        entry = {
            "key":      key,
            "label":    label,
            "required": required,
            "set":      is_set,
            "tip":      tip,
            "preview":  f"{raw[:4]}…" if (is_set and len(raw) > 4) else ("(set)" if is_set else ""),
        }
        groups.setdefault(group, []).append(entry)

    return {
        "groups":           [{"name": k, "vars": v} for k, v in groups.items()],
        "all_required_set": all_required_set,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Reset
# ─────────────────────────────────────────────────────────────────────────────

class ResetRequest(BaseModel):
    confirmation: str  # must equal "RESET"


@router.post("/reset")
async def run_reset(body: ResetRequest):
    """Wipe all agent box storage. Requires confirmation = 'RESET'."""
    if body.confirmation != "RESET":
        return {"ok": False, "error": "Confirmation token must be exactly 'RESET'"}

    if not RESET_SCRIPT.exists():
        return {"ok": False, "error": f"Reset script not found: {RESET_SCRIPT}"}

    if _running.get("reset"):
        return {"ok": False, "error": "Reset already in progress"}

    venv_python = _ROOT / "scripts" / ".venv" / "bin" / "python"
    python_bin  = str(venv_python) if venv_python.exists() else sys.executable

    _running["reset"] = True

    async def _run():
        try:
            proc = await asyncio.create_subprocess_exec(
                python_bin, str(RESET_SCRIPT), "--yes",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd=str(RESET_SCRIPT.parent),
            )
            middleware_url = os.getenv("MIDDLEWARE_URL", "http://localhost:8000")
            async with httpx.AsyncClient(timeout=5.0) as client:
                async for raw_line in proc.stdout:
                    line = raw_line.decode(errors="replace").rstrip()
                    if not line:
                        continue
                    kind = "warn" if "reset" in line.lower() else "log"
                    if any(k in line.lower() for k in ("error", "fail")):
                        kind = "error"
                    if any(k in line.lower() for k in ("done", "cleared", "ok", "success")):
                        kind = "ok"
                    log_subprocess_line(line, source="reset")
                    try:
                        await client.post(
                            f"{middleware_url}/api/stream/terminal/emit",
                            json={"line": line, "kind": kind},
                        )
                    except Exception:
                        pass
            await proc.wait()
        finally:
            _running["reset"] = False

    asyncio.create_task(_run())
    return {"ok": True, "task": "reset"}


# ─────────────────────────────────────────────────────────────────────────────
# Genesis
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/genesis")
async def get_genesis():
    """Genesis cohort: addresses, scores, expiry blocks, current block, blocks remaining."""
    from agentid.contract_client import get_agent_score

    genesis_addrs = [
        os.getenv("GENESIS_ADDRESS_1", ""),
        os.getenv("GENESIS_ADDRESS_2", ""),
        os.getenv("GENESIS_ADDRESS_3", ""),
    ]

    try:
        current_block = get_current_block()
    except Exception:
        current_block = 0

    BLOCK_TIME_SEC = 3.9  # Algorand testnet average

    members = []
    for i, addr in enumerate(genesis_addrs, start=1):
        if not addr:
            members.append({
                "index": i, "address": "", "score": None, "genesis_score": None,
                "expiry_block": None, "blocks_remaining": None,
                "seconds_remaining": None, "active": False,
                "error": "Address not configured",
            })
            continue
        try:
            sr = get_agent_score(addr)
            attest          = sr.attestations if sr.attestations else None
            expiry          = attest.genesis_expiry_block if attest else 0
            remaining_blocks = max(0, expiry - current_block) if expiry else 0
            members.append({
                "index":             i,
                "address":           addr,
                "score":             sr.score,
                "genesis_score":     getattr(attest, "genesis_score", 50) if attest else 50,
                "expiry_block":      expiry,
                "blocks_remaining":  remaining_blocks,
                "seconds_remaining": round(remaining_blocks * BLOCK_TIME_SEC),
                "active":            bool(attest and attest.genesis_score > 0 and remaining_blocks > 0),
                "error":             None,
            })
        except Exception as exc:
            members.append({
                "index": i, "address": addr, "score": None, "genesis_score": None,
                "expiry_block": None, "blocks_remaining": None, "seconds_remaining": None,
                "active": False, "error": str(exc)[:120],
            })

    return {
        "current_block":  current_block,
        "members":        members,
        "block_time_sec": BLOCK_TIME_SEC,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Disputes summary
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/disputes")
async def get_disputes():
    """Dispute counts and score impact for all demo agents."""
    from agentid.contract_client import get_agent_score

    all_agents = [
        {"key": "seller_a", "label": "Seller-A", "env": "SELLER_A_ADDRESS"},
        {"key": "seller_b", "label": "Seller-B", "env": "SELLER_B_ADDRESS"},
        {"key": "buyer",    "label": "Buyer",     "env": "BUYER_ADDRESS"},
    ]
    results = []
    for a in all_agents:
        address = os.getenv(a["env"], "")
        if not address:
            results.append({
                "key": a["key"], "label": a["label"],
                "address": "", "score": None, "dispute_count": 0,
                "settlement_count": 0, "dispute_ratio": None,
                "error": "Not configured",
            })
            continue
        try:
            sr    = get_agent_score(address)
            s     = sr.settlement_count or 0
            d     = sr.dispute_count    or 0
            ratio = round(d / s, 3) if s > 0 else 0
            results.append({
                "key":              a["key"],
                "label":            a["label"],
                "address":          address,
                "score":            sr.score,
                "dispute_count":    d,
                "settlement_count": s,
                "dispute_ratio":    ratio,
                "error":            None,
            })
        except Exception as exc:
            results.append({
                "key": a["key"], "label": a["label"],
                "address": address, "score": None,
                "dispute_count": 0, "settlement_count": 0,
                "dispute_ratio": None, "error": str(exc)[:80],
            })
    return {"agents": results}
