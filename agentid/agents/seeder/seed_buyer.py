"""
AgentID Seeder — Buyer Agent History.

Seeds buyer with:
  - 20+ clean settlements across diverse counterparties
  - Target score: ~65
  - Sandbox certified (1/3 scenario — basic reliability)

Run BEFORE the hackathon demo pitch.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from algosdk import account as algo_account, mnemonic as algo_mnemonic
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import AtomicTransactionComposer, AccountTransactionSigner
from algosdk.abi import Method as ABIMethod

BUYER_ADDRESS    = os.getenv("BUYER_ADDRESS", "")
BUYER_MNEMONIC   = os.getenv("BUYER_MNEMONIC", "")
BUYER_PRIVATE_KEY = os.getenv("BUYER_PRIVATE_KEY", "")
CONTRACT_APP_ID  = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL        = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN      = os.getenv("ALGOD_TOKEN", "")
DEPLOYER_MNEMONIC = os.getenv("DEPLOYER_MNEMONIC", "")
USDC_ASA_ID      = int(os.getenv("USDC_ASA_ID_TESTNET", "10458941"))


def get_algod():
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def get_key(private_key_env, mnemonic_env):
    if private_key_env:
        return private_key_env
    if mnemonic_env:
        return algo_mnemonic.to_private_key(mnemonic_env)
    raise ValueError("No private key or mnemonic configured")


def app_box(address):
    import algosdk.encoding as enc
    return b"ag_" + enc.decode_address(address)


def p(msg):
    print(f"\n[seed-buyer] {msg}")


def pi(msg):
    print(f"  {msg}")


REGISTER_ABI = ABIMethod.undictify({"name": "register_agent", "args": [{"type": "string", "name": "did"}], "returns": {"type": "void"}})
RECORD_ABI   = ABIMethod.undictify({"name": "record_settlement", "args": [{"type": "uint64", "name": "amount"}, {"type": "uint64", "name": "asset_id"}, {"type": "address", "name": "counterparty"}, {"type": "bool", "name": "settled"}], "returns": {"type": "void"}})
SANDBOX_ABI  = ABIMethod.undictify({"name": "set_sandbox_certified", "args": [{"type": "address", "name": "agent"}, {"type": "uint64", "name": "scenarios_passed"}], "returns": {"type": "void"}})


def call_abi(algod, method, sender, signer, args, boxes=None):
    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2_000
    atc = AtomicTransactionComposer()
    atc.add_method_call(
        app_id=CONTRACT_APP_ID,
        method=method,
        sender=sender,
        sp=sp,
        signer=signer,
        method_args=args,
        boxes=boxes or [(CONTRACT_APP_ID, app_box(sender))],
    )
    return atc.execute(algod, 10)


def main():
    if not BUYER_ADDRESS:
        print("[ERROR] BUYER_ADDRESS not set")
        sys.exit(1)
    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  AgentID Seeder — Buyer Agent")
    print("=" * 60)

    algod = get_algod()
    buyer_key = get_key(BUYER_PRIVATE_KEY, BUYER_MNEMONIC)
    signer = AccountTransactionSigner(buyer_key)

    # Register
    p("Registering buyer on AgentID...")
    try:
        call_abi(algod, REGISTER_ABI, BUYER_ADDRESS, signer, [f"did:algo:{BUYER_ADDRESS}"])
        pi("registered")
    except Exception as exc:
        pi(f"register: {exc}")

    # 22 clean settlements with 15 different counterparties
    p("Recording 22 clean settlements...")
    import algosdk.encoding as _enc
    counterparties = [algo_account.generate_account()[1] for _ in range(15)]
    for i in range(22):
        cp = counterparties[i % 15]
        try:
            cp_box = _enc.decode_address(BUYER_ADDRESS) + _enc.decode_address(cp)
            call_abi(
                algod, RECORD_ABI, BUYER_ADDRESS, signer,
                [750_000 + i * 10_000, USDC_ASA_ID, cp, True],
                boxes=[
                    (CONTRACT_APP_ID, app_box(BUYER_ADDRESS)),
                    (CONTRACT_APP_ID, cp_box),
                ]
            )
            pi(f"  settlement {i + 1}/22 ✓")
        except Exception as exc:
            pi(f"  settlement {i + 1} error: {exc}")
        time.sleep(0.3)

    # Set sandbox certificate (using deployer as admin)
    if DEPLOYER_MNEMONIC:
        deployer_key = algo_mnemonic.to_private_key(DEPLOYER_MNEMONIC)
        deployer_addr = algo_account.address_from_private_key(deployer_key)
        deployer_signer = AccountTransactionSigner(deployer_key)
        p("Setting Sandbox certificate (1/3 scenarios)...")
        try:
            call_abi(
                algod, SANDBOX_ABI, deployer_addr, deployer_signer,
                [BUYER_ADDRESS, 1],
                boxes=[(CONTRACT_APP_ID, app_box(BUYER_ADDRESS))]
            )
            pi("Sandbox certified ✓")
        except Exception as exc:
            pi(f"Sandbox cert error: {exc}")

    p("Buyer seeding complete. Expected score: ~65, tier: Trusted")
    print("  ─── done ───\n")


if __name__ == "__main__":
    main()
