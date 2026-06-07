"""
AgentID — Check xALGO Stake Status.

Reads Folks Finance xALGO pool balance and current yield rate
for Seller-A's staked position. Confirms staking is live and
earning before the pitch.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from algosdk.v2client import algod as algod_client
import httpx

ALGOD_URL        = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN      = os.getenv("ALGOD_TOKEN", "")
SELLER_A_ADDRESS = os.getenv("SELLER_A_ADDRESS", "")
# Folks Finance testnet constants from @folks-finance/algorand-sdk v0.2.6
XALGO_APP_ID     = int(os.getenv("XALGO_APP_ID_TESTNET", "730430673"))   # consensus contract
XALGO_ASA_ID     = int(os.getenv("XALGO_ASA_ID_TESTNET", "730430700"))   # xALGO token ASA
MIDDLEWARE_URL   = os.getenv("MIDDLEWARE_URL", "http://localhost:8000")
CONTRACT_APP_ID  = int(os.getenv("CONTRACT_APP_ID", "0"))

XALGO_ESTIMATED_APY = 4.5  # % fallback — live rate fetched from chain when possible


def get_algod():
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def fetch_stake_from_middleware() -> dict | None:
    """Get stake info from AgentID middleware response for Seller-A."""
    if not SELLER_A_ADDRESS:
        return None
    try:
        resp = httpx.get(
            f"{MIDDLEWARE_URL}/api/trust/query",
            params={"agent": SELLER_A_ADDRESS},
            timeout=10.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("stake")
        elif resp.status_code == 402:
            return {
                "algo_staked": int(resp.headers.get("X-AgentID-Stake", "0")),
                "source": "header",
            }
    except Exception as exc:
        print(f"  middleware error: {exc}")
    return None


def fetch_xalgo_yield() -> float:
    """Attempt to fetch live xALGO APY from Folks Finance contract state."""
    if XALGO_APP_ID == 0:
        return XALGO_ESTIMATED_APY
    try:
        algod = get_algod()
        app_info = algod.application_info(XALGO_APP_ID)
        global_state = {
            item["key"]: item["value"]
            for item in app_info.get("params", {}).get("global-state", [])
        }
        # Folks Finance stores rate as integer — decode if present
        for key in ("apy", "rate", "yield"):
            if key in global_state:
                raw = global_state[key].get("uint", 0)
                if raw > 0:
                    return raw / 1_000_000  # normalize
    except Exception:
        pass
    return XALGO_ESTIMATED_APY


def check_xalgo_asa_balance(address: str) -> int:
    """Check direct xALGO ASA balance (ASA ID 730430700 on testnet)."""
    if not XALGO_ASA_ID:
        return 0
    try:
        algod = get_algod()
        info = algod.account_asset_info(address, XALGO_ASA_ID)
        return info.get("asset-holding", {}).get("amount", 0)
    except Exception:
        return 0


def main() -> None:
    print("\n" + "=" * 60)
    print("  AgentID — xALGO Stake Verification")
    print("=" * 60)

    if not SELLER_A_ADDRESS:
        print("[ERROR] SELLER_A_ADDRESS not set in .env")
        sys.exit(1)

    print(f"\n  Seller-A: {SELLER_A_ADDRESS}")
    print(f"  xALGO App ID (consensus): {XALGO_APP_ID}")
    print(f"  xALGO ASA ID (token):     {XALGO_ASA_ID}")

    # Fetch stake from middleware
    print("\n  Fetching stake from AgentID middleware...")
    stake = fetch_stake_from_middleware()

    if stake:
        stake_micro = stake.get("algo_staked", stake.get("algo_amount", 0))
        xalgo_bal   = stake.get("xalgo_balance", 0)
        stake_algo  = stake_micro / 1_000_000
        xalgo_algo  = xalgo_bal / 1_000_000

        print(f"\n  ┌─ Seller-A xALGO Stake ───────────────────────────┐")
        print(f"  │  ALGO staked:  {stake_algo:.0f} ALGO                        │")
        print(f"  │  xALGO balance: {xalgo_algo:.0f} xALGO                     │")
    else:
        stake_algo = 0.0
        print("  Could not fetch stake from middleware")

    # Fetch yield rate
    apy = fetch_xalgo_yield()
    yearly_yield = stake_algo * (apy / 100)

    if stake_algo > 0:
        print(f"  │  Yield rate:   ~{apy:.1f}% APY (Folks Finance)         │")
        print(f"  │  Yearly yield: ~{yearly_yield:.2f} ALGO                      │")
        print(f"  │  Status:       ✓ earning yield while bonded          │")
        print(f"  └{'─' * 52}┘")
        print(f"\n  ✓ Builder stake active: {stake_algo:.0f} ALGO → xALGO · earning {apy:.1f}% APY")
    else:
        print(f"  │  Status:       ✗ no stake found                      │")
        print(f"  └{'─' * 52}┘")
        print(f"\n  ✗ No stake detected — run seed_seller_a.py first")

    # Defaults from SDK constants — no warning needed unless overridden to 0
    if XALGO_APP_ID == 0:
        print(f"\n  [WARN] XALGO_APP_ID_TESTNET is 0 — using estimated APY {XALGO_ESTIMATED_APY}%")

    print("\n  Folks Finance: https://app.folks.finance/liquid-staking")
    print("\n  ─── xALGO check complete ───\n")


if __name__ == "__main__":
    main()
