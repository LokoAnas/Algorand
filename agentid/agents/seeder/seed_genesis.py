"""
AgentID Seeder — Genesis Protocol Initialization.

Calls genesis_initialize() on the AgentID contract to assign
Genesis Score 50 to 3 founding cohort addresses.
Prints expiry block numbers.

Run ONCE after contract deployment.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from algosdk import mnemonic as algo_mnemonic, account as algo_account
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import AtomicTransactionComposer, AccountTransactionSigner
from algosdk.abi import Method as ABIMethod

CONTRACT_APP_ID   = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL         = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN       = os.getenv("ALGOD_TOKEN", "")
DEPLOYER_MNEMONIC = os.getenv("DEPLOYER_MNEMONIC", "")
GENESIS_ADDRESS_1 = os.getenv("GENESIS_ADDRESS_1", "")
GENESIS_ADDRESS_2 = os.getenv("GENESIS_ADDRESS_2", "")
GENESIS_ADDRESS_3 = os.getenv("GENESIS_ADDRESS_3", "")

# Genesis score decays over 1,296,000 blocks (~30 days on Algorand testnet)
GENESIS_DECAY_BLOCKS = 1_296_000


def get_algod():
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def p(msg):
    print(f"\n[seed-genesis] {msg}")


def pi(msg):
    print(f"  {msg}")


GENESIS_ABI = ABIMethod.undictify({
    "name": "genesis_initialize",
    "args": [
        {"type": "address", "name": "member1"},
        {"type": "address", "name": "member2"},
        {"type": "address", "name": "member3"},
    ],
    "returns": {"type": "void"},
})


def main():
    if not DEPLOYER_MNEMONIC:
        print("[ERROR] DEPLOYER_MNEMONIC not set in .env")
        sys.exit(1)
    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set in .env")
        sys.exit(1)

    members = [GENESIS_ADDRESS_1, GENESIS_ADDRESS_2, GENESIS_ADDRESS_3]
    missing = [f"GENESIS_ADDRESS_{i+1}" for i, m in enumerate(members) if not m]
    if missing:
        print(f"[ERROR] Not set in .env: {', '.join(missing)}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  AgentID Genesis Protocol Initialization")
    print("=" * 60)

    algod = get_algod()
    deployer_key = algo_mnemonic.to_private_key(DEPLOYER_MNEMONIC)
    deployer_addr = algo_account.address_from_private_key(deployer_key)
    signer = AccountTransactionSigner(deployer_key)

    status = algod.status()
    current_block = status.get("last-round", 0)
    expiry_block = current_block + GENESIS_DECAY_BLOCKS

    p(f"Current block: {current_block}")
    p(f"Genesis expiry block: {expiry_block} (~30 days from now)")
    p(f"Initializing genesis cohort...")
    pi(f"Member 1: {GENESIS_ADDRESS_1}")
    pi(f"Member 2: {GENESIS_ADDRESS_2}")
    pi(f"Member 3: {GENESIS_ADDRESS_3}")

    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2_000

    atc = AtomicTransactionComposer()
    import algosdk.encoding as enc
    boxes = [(CONTRACT_APP_ID, b"ag_" + enc.decode_address(m)) for m in members]

    atc.add_method_call(
        app_id=CONTRACT_APP_ID,
        method=GENESIS_ABI,
        sender=deployer_addr,
        sp=sp,
        signer=signer,
        method_args=members,
        boxes=boxes,
    )

    try:
        result = atc.execute(algod, 10)
        p("genesis_initialize() confirmed on-chain")
        pi(f"Transaction: {result.tx_ids[0] if result.tx_ids else 'unknown'}")
    except Exception as exc:
        p(f"genesis_initialize error: {exc}")
        sys.exit(1)

    print()
    print("  Genesis Panel (for UI display):")
    print("  ┌──────────────────────────────────────────────────┐")
    for addr in members:
        print(f"  │  {addr[:20]}...  Genesis Score: 50 — expires #{expiry_block}  │")
    print("  └──────────────────────────────────────────────────┘")
    print()
    print("  Training wheels expire automatically via time-decay.")
    print("  No governance decision required for removal.")
    print("\n  ─── genesis initialization complete ───\n")


if __name__ == "__main__":
    main()
