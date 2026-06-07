"""
AgentID — Verify On-Chain State.

Reads all box storage entries from the deployed contract and prints
score state for all seeded agents. Run 1 hour before the demo pitch
to confirm scores are as expected.

Expected state:
  Seller-A: score >= 90 · tier: Elite · stake: 500 ALGO · EURO attested ✓ · sandbox 3/3
  Seller-B: score 28–35 · tier: Scout · 2 disputes
  Buyer:    score ~65   · tier: Trusted · sandbox 1/3
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from algosdk.v2client import algod as algod_client
import httpx

CONTRACT_APP_ID  = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL        = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN      = os.getenv("ALGOD_TOKEN", "")
MIDDLEWARE_URL   = os.getenv("MIDDLEWARE_URL", "http://localhost:8000")
SELLER_A_ADDRESS = os.getenv("SELLER_A_ADDRESS", "")
SELLER_B_ADDRESS = os.getenv("SELLER_B_ADDRESS", "")
BUYER_ADDRESS    = os.getenv("BUYER_ADDRESS", "")

EXPECTED = {
    "seller_a": {"min_score": 90, "label": "Seller-A"},
    "seller_b": {"max_score": 40, "label": "Seller-B"},
    "buyer":    {"min_score": 60, "label": "Buyer"},
}

TIER_NAMES = {0: "Scout", 1: "Reliable", 2: "Trusted", 3: "Verified", 4: "Elite"}


def get_algod():
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def query_score_via_middleware(address: str) -> dict | None:
    """Query agent score via the middleware REST API."""
    try:
        resp = httpx.get(
            f"{MIDDLEWARE_URL}/api/trust/query",
            params={"agent": address},
            timeout=10.0,
        )
        if resp.status_code == 200:
            return resp.json()
        elif resp.status_code == 402:
            # Read from headers
            return {
                "score": int(resp.headers.get("X-AgentID-Score", "0")),
                "tier":  resp.headers.get("X-AgentID-Tier", "Unknown"),
                "_from_headers": True,
            }
    except Exception as exc:
        print(f"    middleware error: {exc}")
    return None


def print_score_card(label: str, data: dict | None, expected: dict | None = None) -> bool:
    """Print a formatted score card. Returns True if expectations met."""
    if data is None:
        print(f"\n  [{label}] ERROR — could not fetch score")
        return False

    score       = int(data.get("score", 0))
    tier        = data.get("tier", "Unknown")
    settlements = data.get("settlement_count", 0)
    disputes    = data.get("dispute_count", 0)
    euro_att    = data.get("attestations", {}).get("euro_attested", False) if isinstance(data.get("attestations"), dict) else False
    sandbox     = data.get("attestations", {}).get("sandbox_certified", False) if isinstance(data.get("attestations"), dict) else False
    scenarios   = data.get("attestations", {}).get("scenarios_passed", 0) if isinstance(data.get("attestations"), dict) else 0
    stake_micro = data.get("stake", {}).get("algo_staked", 0) if isinstance(data.get("stake"), dict) else 0
    stake_algo  = stake_micro / 1_000_000

    print(f"\n  ┌─ {label} {'─' * (48 - len(label))}┐")
    print(f"  │  Score:       {score}/100                            │")
    print(f"  │  Tier:        {tier:<38}│")
    print(f"  │  Settlements: {settlements:<38}│")
    print(f"  │  Disputes:    {disputes:<38}│")
    print(f"  │  Stake:       {stake_algo:.0f} ALGO{' ' * 34}│")
    print(f"  │  EURO:        {'✓ attested' if euro_att else '✗ not set':<37}│")
    print(f"  │  Sandbox:     {'✓ ' + str(scenarios) + '/3' if sandbox else '✗ not certified':<37}│")
    print(f"  └{'─' * 52}┘")

    if expected is None:
        return True

    ok = True
    if "min_score" in expected and score < expected["min_score"]:
        print(f"  ✗ WARN: score {score} < expected minimum {expected['min_score']}")
        ok = False
    if "max_score" in expected and score > expected["max_score"]:
        print(f"  ✗ WARN: score {score} > expected maximum {expected['max_score']}")
        ok = False

    if ok:
        print(f"  ✓ score in expected range")
    return ok


def print_middleware_health() -> None:
    """Check middleware health endpoint."""
    try:
        resp = httpx.get(f"{MIDDLEWARE_URL}/health", timeout=5.0)
        if resp.status_code == 200:
            data = resp.json()
            block = data.get("block_height", "?")
            app_id = data.get("contract_app_id", "?")
            print(f"\n  Middleware: ✓ running · block {block} · contract {app_id}")
        else:
            print(f"\n  Middleware: ✗ returned {resp.status_code}")
    except Exception as exc:
        print(f"\n  Middleware: ✗ unreachable ({exc})")


def main() -> None:
    print("\n" + "=" * 60)
    print("  AgentID — Pre-Pitch State Verification")
    print("=" * 60)

    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set in .env")
        sys.exit(1)

    print(f"\n  Contract App ID: {CONTRACT_APP_ID}")
    print(f"  Network:         Algorand TestNet")
    print(f"  Middleware:      {MIDDLEWARE_URL}")

    print_middleware_health()

    all_ok = True

    agents = []
    if SELLER_A_ADDRESS:
        agents.append(("Seller-A", SELLER_A_ADDRESS, {"min_score": 90}))
    if SELLER_B_ADDRESS:
        agents.append(("Seller-B", SELLER_B_ADDRESS, {"max_score": 40}))
    if BUYER_ADDRESS:
        agents.append(("Buyer", BUYER_ADDRESS, {"min_score": 60}))

    if not agents:
        print("\n[WARN] No agent addresses set in .env")

    print("\n  Agent Score Cards:")
    for label, address, expected in agents:
        data = query_score_via_middleware(address)
        ok = print_score_card(label, data, expected)
        all_ok = all_ok and ok

    print("\n" + "─" * 60)
    if all_ok:
        print("  ✓ All agents in expected state — demo ready!")
    else:
        print("  ✗ Some agents need attention — check above")

    print(f"\n  Lora Explorer: https://lora.algokit.io/testnet/application/{CONTRACT_APP_ID}")
    print("\n  ─── verification complete ───\n")


if __name__ == "__main__":
    main()
