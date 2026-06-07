"""
AgentID Buyer Agent — main demo loop.

Runs every 15 seconds. Queries both sellers via AgentID middleware,
enforces score floor, calls Bedrock to select best seller, then sends
USDC and EURO payments.

Terminal output exactly matches the demo strategy format.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import time
from pathlib import Path

import httpx

from dotenv import load_dotenv

# ── .env loading ──────────────────────────────────────────────────────────────
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)

# ── logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.WARNING,  # keep noisy SDK logs quiet during demo
    format="%(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

# ── local imports ─────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

from bedrock_client import BedrockClient
from decision_engine import DecisionEngine
from payment_client import X402PaymentClient, TrustScoreTooLow


# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

def _require(key: str) -> str:
    val = os.getenv(key, "")
    if not val:
        print(f"[ERROR] {key} is not set in .env — cannot start buyer agent")
        sys.exit(1)
    return val


MIDDLEWARE_URL      = os.getenv("MIDDLEWARE_URL", "http://localhost:8000")
SELLER_URL          = os.getenv("SELLER_URL", "http://localhost:8001")
SELLER_A_ADDRESS    = os.getenv("SELLER_A_ADDRESS", "")
SELLER_B_ADDRESS    = os.getenv("SELLER_B_ADDRESS", "")
BUYER_ADDRESS       = os.getenv("BUYER_ADDRESS", "")
BUYER_PRIVATE_KEY   = os.getenv("BUYER_PRIVATE_KEY", "")
USDC_ASA_ID         = int(os.getenv("USDC_ASA_ID_TESTNET", "10458941"))
EURO_ASA_ID         = int(os.getenv("EURO_ASA_ID_TESTNET", "0"))
SCORE_FLOOR         = int(os.getenv("SCORE_FLOOR", "60"))
LOOP_INTERVAL       = int(os.getenv("LOOP_INTERVAL_SECONDS", "15"))
AWS_REGION          = os.getenv("AWS_REGION", "us-east-1")


# ─────────────────────────────────────────────────────────────────────────────
# SSE emit — fire-and-forget push to demo UI terminal panel
# ─────────────────────────────────────────────────────────────────────────────

_http_emit: httpx.AsyncClient | None = None


async def _do_emit(line: str, kind: str) -> None:
    global _http_emit
    if _http_emit is None:
        _http_emit = httpx.AsyncClient(timeout=2.0)
    try:
        await _http_emit.post(
            f"{MIDDLEWARE_URL}/api/stream/terminal/emit",
            json={"line": line, "kind": kind},
        )
    except Exception:
        pass


async def _do_heartbeat() -> None:
    global _http_emit
    if _http_emit is None:
        _http_emit = httpx.AsyncClient(timeout=2.0)
    try:
        await _http_emit.post(f"{MIDDLEWARE_URL}/api/admin/buyer/heartbeat", json={})
    except Exception:
        pass


def _emit_bg(line: str, kind: str = "log") -> None:
    """Schedule a background emit without blocking the buyer loop."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(_do_emit(line, kind))
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# Terminal print helpers (exact demo format)
# ─────────────────────────────────────────────────────────────────────────────

def _kind_for(msg: str) -> str:
    if "✓" in msg or "200 OK" in msg or "confirmed" in msg:
        return "ok"
    if "✗" in msg or "402" in msg or "failed" in msg or "ERROR" in msg:
        return "error"
    if "Rule A" in msg or "Rule B" in msg:
        return "rule"
    if "score" in msg.lower() and "→" in msg:
        return "score"
    return "log"


def p(msg: str, kind: str | None = None) -> None:
    """Print a top-level event line and emit to demo UI."""
    line = f"▶ {msg}"
    print(f"\n{line}")
    _emit_bg(line, kind or _kind_for(msg))


def pi(msg: str, kind: str | None = None) -> None:
    """Print an indented step and emit to demo UI."""
    line = f"  {msg}"
    print(line)
    _emit_bg(line, kind or _kind_for(msg))


def sep() -> None:
    print()


# ─────────────────────────────────────────────────────────────────────────────
# Score fetching & display
# ─────────────────────────────────────────────────────────────────────────────

async def fetch_and_display_score(
    client: X402PaymentClient,
    agent_address: str,
    label: str,
) -> dict | None:
    """
    Fetch AgentID score for one agent, print the score line, check floor.

    Returns score dict or None if below floor.
    """
    p(f"querying AgentID for {label}...")

    try:
        score_data = await client.query_score(agent_address)
    except TrustScoreTooLow as exc:
        pi(f"score: {exc.score} ✗ threshold not met (floor: {SCORE_FLOOR})  tier: {exc.tier}")
        pi("402 Insufficient Trust Score — skipping, trying next provider")
        return None
    except Exception as exc:
        pi(f"score query failed: {exc}")
        pi("skipping this seller")
        return None

    score  = score_data.get("score", 0)
    tier   = score_data.get("tier", "Scout")
    stake  = score_data.get("stake", {}).get("algo_staked", 0) / 1_000_000
    fee    = score_data.get("fee_rate", 0.003) * 100

    if score < SCORE_FLOOR:
        pi(f"score: {score} ✗ threshold not met (floor: {SCORE_FLOOR})  tier: {tier}")
        pi("402 Insufficient Trust Score — skipping, trying next provider")
        return None

    euro_attested = score_data.get("attestations", {}).get("euro_attested", False)
    euro_flag     = " · EURO attested ✓" if euro_attested else ""
    stake_str     = f"{stake:.0f} ALGO (xALGO)" if stake > 0 else "no stake"

    pi(
        f"score: {score} ✓ threshold met (floor: {SCORE_FLOOR})"
        f"  tier: {tier}"
        f"  fee-tier: {fee:.2f}%"
        f"  stake: {stake_str}"
        f"{euro_flag}"
    )

    score_data["_label"] = label
    score_data["_address"] = agent_address
    return score_data


# ─────────────────────────────────────────────────────────────────────────────
# One buyer loop iteration
# ─────────────────────────────────────────────────────────────────────────────

async def run_one_iteration(
    client: X402PaymentClient,
    engine: DecisionEngine,
    iteration: int,
) -> None:
    """Run a single buy iteration: query → decide → pay USDC → pay EURO."""

    p(f"buyer-agent loop #{iteration}")

    sellers_to_query = []
    if SELLER_A_ADDRESS:
        sellers_to_query.append((SELLER_A_ADDRESS, "seller-A"))
    if SELLER_B_ADDRESS:
        sellers_to_query.append((SELLER_B_ADDRESS, "seller-B"))

    if not sellers_to_query:
        pi("No seller addresses configured — set SELLER_A_ADDRESS / SELLER_B_ADDRESS in .env")
        return

    # ── Query all sellers ─────────────────────────────────────────────────────
    qualified: list[dict] = []
    for addr, label in sellers_to_query:
        result = await fetch_and_display_score(client, addr, label)
        if result:
            qualified.append(result)

    if not qualified:
        pi("No sellers passed the trust floor — no payment this round")
        return

    # ── Bedrock decision ──────────────────────────────────────────────────────
    chosen = engine.select(qualified)
    if not chosen:
        pi("Bedrock could not select a seller — skipping round")
        return

    chosen_addr  = chosen["chosen_address"]
    chosen_label = next(
        (label for addr, label in sellers_to_query if addr == chosen_addr),
        "seller-?"
    )

    p(f"Bedrock selected {chosen_label}: {chosen.get('reason', '')}")

    # ── USDC payment ──────────────────────────────────────────────────────────
    try:
        await client.pay_seller_usdc(chosen_addr, amount_micro=10_000)
    except TrustScoreTooLow as exc:
        pi(f"Buyer score {exc.score} < seller floor {exc.floor} — seller rejected payment")
    except Exception as exc:
        pi(f"USDC payment failed: {exc}")

    # ── EURO payment ──────────────────────────────────────────────────────────
    if EURO_ASA_ID > 0:
        try:
            await client.pay_seller_euro(chosen_addr, amount_micro=10_000)
        except Exception as exc:
            pi(f"EURO payment failed: {exc}")
    else:
        pi("EURO_ASA_ID_TESTNET not configured — skipping EURO payment")


# ─────────────────────────────────────────────────────────────────────────────
# Main entry point
# ─────────────────────────────────────────────────────────────────────────────

async def main() -> None:
    if not BUYER_ADDRESS:
        print("[ERROR] BUYER_ADDRESS not set in .env")
        sys.exit(1)
    if not BUYER_PRIVATE_KEY:
        print("[ERROR] BUYER_PRIVATE_KEY not set in .env")
        sys.exit(1)

    p("buyer-agent starting...", "info")
    pi(f"buyer:         {BUYER_ADDRESS[:12]}...{BUYER_ADDRESS[-6:]}", "info")
    pi(f"middleware:    {MIDDLEWARE_URL}", "info")
    pi(f"seller:        {SELLER_URL}", "info")
    pi(f"score_floor:   {SCORE_FLOOR}", "info")
    pi(f"loop_interval: {LOOP_INTERVAL}s", "info")
    pi(f"USDC ASA ID:   {USDC_ASA_ID}", "info")
    pi(f"EURO ASA ID:   {EURO_ASA_ID or 'NOT CONFIGURED'}", "info")

    client = X402PaymentClient(
        middleware_url=MIDDLEWARE_URL,
        seller_url=SELLER_URL,
        buyer_address=BUYER_ADDRESS,
        buyer_private_key=BUYER_PRIVATE_KEY,
        usdc_asset_id=USDC_ASA_ID,
        euro_asset_id=EURO_ASA_ID,
        score_floor=SCORE_FLOOR,
    )

    bedrock = BedrockClient(region=AWS_REGION)
    engine  = DecisionEngine(bedrock_client=bedrock, score_floor=SCORE_FLOOR)

    iteration = 0
    try:
        while True:
            iteration += 1
            await _do_heartbeat()
            try:
                await run_one_iteration(client, engine, iteration)
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                pi(f"Unexpected error in loop #{iteration}: {exc}")
                logger.exception("buyer loop error")

            _line = f"  ─── sleeping {LOOP_INTERVAL}s until next round ───"
            print(f"\n{_line}")
            _emit_bg(_line, "info")
            await asyncio.sleep(LOOP_INTERVAL)
    except KeyboardInterrupt:
        print("\n\n▶ buyer-agent stopped by user")
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
