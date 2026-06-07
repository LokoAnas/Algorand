"""
AgentID — Create Testnet Wallets.

Generates fresh Algorand testnet wallets for all demo agents:
  - Seller-A
  - Seller-B
  - Buyer
  - 3 Genesis cohort addresses

Funds each from Algonode testnet dispenser (10 ALGO).
Writes addresses + mnemonics to each sub-project .env file.

Run once at the start of the hackathon.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import httpx
from algosdk import account, mnemonic as algo_mnemonic

ROOT = Path(__file__).parent.parent

DISPENSER_URL = "https://bank.testnet.algorand.network/dispense"
FUND_AMOUNT   = 10_000_000  # 10 ALGO


def generate_wallet(name: str) -> dict:
    pk, addr = account.generate_account()
    mn = algo_mnemonic.from_private_key(pk)
    return {"name": name, "address": addr, "private_key": pk, "mnemonic": mn}


def fund_wallet(address: str, name: str) -> bool:
    try:
        resp = httpx.post(
            DISPENSER_URL,
            json={"receiver": address, "amount": FUND_AMOUNT},
            timeout=15.0,
        )
        if resp.status_code in (200, 201):
            print(f"  ✓ funded {name}: {FUND_AMOUNT // 1_000_000} ALGO")
            return True
        else:
            print(f"  ✗ dispenser {resp.status_code} for {name}: {resp.text[:80]}")
            return False
    except Exception as exc:
        print(f"  ✗ dispenser error for {name}: {exc}")
        return False


def update_env(env_path: Path, updates: dict[str, str]) -> None:
    """Merge key=value updates into an .env file, preserving existing lines."""
    env_path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                existing[k.strip()] = v.strip()
    existing.update(updates)
    lines = [f"{k}={v}" for k, v in sorted(existing.items())]
    env_path.write_text("\n".join(lines) + "\n")


def main() -> None:
    print("\n" + "=" * 60)
    print("  AgentID — Create Testnet Wallets")
    print("=" * 60)

    wallets = {
        "seller_a":  generate_wallet("Seller-A"),
        "seller_b":  generate_wallet("Seller-B"),
        "buyer":     generate_wallet("Buyer"),
        "genesis_1": generate_wallet("Genesis-1"),
        "genesis_2": generate_wallet("Genesis-2"),
        "genesis_3": generate_wallet("Genesis-3"),
    }

    # Print summary
    print("\nGenerated wallets:")
    for key, w in wallets.items():
        print(f"  {w['name']}: {w['address']}")

    # Fund wallets
    print("\nFunding from testnet dispenser...")
    for key, w in wallets.items():
        fund_wallet(w["address"], w["name"])
        time.sleep(1)  # avoid rate limit

    # Write to .env files
    print("\nWriting to .env files...")

    sa = wallets["seller_a"]
    sb = wallets["seller_b"]
    bu = wallets["buyer"]
    g1 = wallets["genesis_1"]
    g2 = wallets["genesis_2"]
    g3 = wallets["genesis_3"]

    # Root .env
    root_env = ROOT / ".env"
    update_env(root_env, {
        "SELLER_A_ADDRESS":  sa["address"],
        "SELLER_A_MNEMONIC": sa["mnemonic"],
        "SELLER_B_ADDRESS":  sb["address"],
        "SELLER_B_MNEMONIC": sb["mnemonic"],
        "BUYER_ADDRESS":     bu["address"],
        "BUYER_MNEMONIC":    bu["mnemonic"],
        "GENESIS_ADDRESS_1": g1["address"],
        "GENESIS_ADDRESS_2": g2["address"],
        "GENESIS_ADDRESS_3": g3["address"],
        "ALGOD_URL": "https://testnet-api.algonode.cloud",
        "USDC_ASA_ID_TESTNET": "10458941",
    })
    print(f"  ✓ {root_env}")

    # middleware/.env
    update_env(ROOT / "middleware" / ".env", {
        "AVM_ADDRESS": sa["address"],
        "FACILITATOR_URL": "https://facilitator.goplausible.xyz",
        "ALGOD_URL": "https://testnet-api.algonode.cloud",
        "USDC_ASA_ID_TESTNET": "10458941",
    })
    print(f"  ✓ middleware/.env")

    # agents/buyer/.env
    update_env(ROOT / "agents" / "buyer" / ".env", {
        "BUYER_ADDRESS":     bu["address"],
        "BUYER_PRIVATE_KEY": bu["private_key"],
        "SELLER_A_ADDRESS":  sa["address"],
        "SELLER_B_ADDRESS":  sb["address"],
        "MIDDLEWARE_URL": "http://localhost:8000",
        "SELLER_URL":     "http://localhost:8001",
        "AWS_REGION": "us-east-1",
        "SCORE_FLOOR": "60",
        "LOOP_INTERVAL_SECONDS": "15",
        "USDC_ASA_ID_TESTNET": "10458941",
    })
    print(f"  ✓ agents/buyer/.env")

    # agents/seller/.env
    update_env(ROOT / "agents" / "seller" / ".env", {
        "SELLER_ADDRESS":     sa["address"],
        "SELLER_PRIVATE_KEY": sa["private_key"],
        "FACILITATOR_URL": "https://facilitator.goplausible.xyz",
        "ALGOD_URL": "https://testnet-api.algonode.cloud",
        "USDC_ASA_ID_TESTNET": "10458941",
        "PORT": "8001",
    })
    print(f"  ✓ agents/seller/.env")

    # agents/attacker/.env
    update_env(ROOT / "agents" / "attacker" / ".env", {
        "SELLER_A_ADDRESS": sa["address"],
        "MIDDLEWARE_URL":   "http://localhost:8000",
        "ALGOD_URL": "https://testnet-api.algonode.cloud",
    })
    print(f"  ✓ agents/attacker/.env")

    # agents/seeder/.env
    update_env(ROOT / "agents" / "seeder" / ".env", {
        "SELLER_A_ADDRESS":    sa["address"],
        "SELLER_A_PRIVATE_KEY": sa["private_key"],
        "SELLER_A_MNEMONIC":   sa["mnemonic"],
        "SELLER_B_ADDRESS":    sb["address"],
        "SELLER_B_PRIVATE_KEY": sb["private_key"],
        "SELLER_B_MNEMONIC":   sb["mnemonic"],
        "BUYER_ADDRESS":       bu["address"],
        "BUYER_PRIVATE_KEY":   bu["private_key"],
        "BUYER_MNEMONIC":      bu["mnemonic"],
        "GENESIS_ADDRESS_1":   g1["address"],
        "GENESIS_ADDRESS_2":   g2["address"],
        "GENESIS_ADDRESS_3":   g3["address"],
        "SELLER_URL": "http://localhost:8001",
        "MIDDLEWARE_URL": "http://localhost:8000",
        "ALGOD_URL": "https://testnet-api.algonode.cloud",
        "USDC_ASA_ID_TESTNET": "10458941",
        "SCORE_FLOOR": "60",
    })
    print(f"  ✓ agents/seeder/.env")

    print("\n" + "=" * 60)
    print("  IMPORTANT: Save these mnemonics securely!")
    print("=" * 60)
    for key, w in wallets.items():
        print(f"\n  {w['name']}:")
        print(f"    Address:  {w['address']}")
        print(f"    Mnemonic: {w['mnemonic']}")

    print("\n  Next steps:")
    print("  1. Fill in CONTRACT_APP_ID after running: make deploy")
    print("  2. Fill in EURO_ASA_ID_TESTNET when you have it from Quantos")
    print("  3. Fill in AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY in agents/buyer/.env")
    print("  4. Run: make seed")
    print("\n  ─── wallet creation complete ───\n")


if __name__ == "__main__":
    main()
