"""
AgentID Seeder — Seller-B (Weak History for Demo Contrast).

Seeds Seller-B with:
  - 6 settlements
  - 2 upheld disputes
  - No stake, no attestation, no sandbox cert
  - Target score: 28–35

Run BEFORE the hackathon demo pitch.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from algosdk import account as algo_account, mnemonic as algo_mnemonic, transaction as atxn
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer,
    AccountTransactionSigner,
    TransactionWithSigner,
)
from algosdk.abi import Method as ABIMethod

SELLER_B_ADDRESS    = os.getenv("SELLER_B_ADDRESS", "")
SELLER_B_MNEMONIC   = os.getenv("SELLER_B_MNEMONIC", "")
SELLER_B_PRIVATE_KEY = os.getenv("SELLER_B_PRIVATE_KEY", "")
CONTRACT_APP_ID     = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL           = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN         = os.getenv("ALGOD_TOKEN", "")
USDC_ASA_ID         = int(os.getenv("USDC_ASA_ID_TESTNET", "10458941"))


def get_algod() -> algod_client.AlgodClient:
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def get_seller_key() -> str:
    if SELLER_B_PRIVATE_KEY:
        return SELLER_B_PRIVATE_KEY
    if SELLER_B_MNEMONIC:
        return algo_mnemonic.to_private_key(SELLER_B_MNEMONIC)
    raise ValueError("SELLER_B_PRIVATE_KEY or SELLER_B_MNEMONIC required")


def app_box_name(address: str) -> bytes:
    import algosdk.encoding as enc
    return b"ag_" + enc.decode_address(address)


def p(msg: str) -> None:
    print(f"\n[seed-seller-B] {msg}")


def pi(msg: str) -> None:
    print(f"  {msg}")


REGISTER_ABI = ABIMethod.undictify({"name": "register_agent", "args": [{"type": "string", "name": "did"}], "returns": {"type": "void"}})
RECORD_ABI   = ABIMethod.undictify({"name": "record_settlement", "args": [{"type": "uint64", "name": "amount"}, {"type": "uint64", "name": "asset_id"}, {"type": "address", "name": "counterparty"}, {"type": "bool", "name": "settled"}], "returns": {"type": "void"}})
DISPUTE_ABI  = ABIMethod.undictify({"name": "file_dispute", "args": [{"type": "address", "name": "disputed_agent"}, {"type": "uint64", "name": "tx_amount"}], "returns": {"type": "void"}})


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
        boxes=boxes or [(CONTRACT_APP_ID, app_box_name(sender))],
    )
    return atc.execute(algod, 10)


def main() -> None:
    if not SELLER_B_ADDRESS:
        print("[ERROR] SELLER_B_ADDRESS not set in .env")
        sys.exit(1)
    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  AgentID Seeder — Seller-B Weak History")
    print("=" * 60)

    algod = get_algod()
    seller_key = get_seller_key()
    signer = AccountTransactionSigner(seller_key)

    # Register
    p("Registering Seller-B...")
    try:
        call_abi(algod, REGISTER_ABI, SELLER_B_ADDRESS, signer, [f"did:algo:{SELLER_B_ADDRESS}"])
        pi("registered")
    except Exception as exc:
        pi(f"register: {exc}")

    # 6 settlements — only 2 counterparties (low diversity)
    p("Recording 6 settlements (low diversity)...")
    import algosdk.encoding as _enc
    counterparties = [algo_account.generate_account()[1] for _ in range(2)]
    for i in range(6):
        cp = counterparties[i % 2]
        try:
            cp_box = _enc.decode_address(SELLER_B_ADDRESS) + _enc.decode_address(cp)
            call_abi(algod, RECORD_ABI, SELLER_B_ADDRESS, signer,
                     [500_000, USDC_ASA_ID, cp, True],
                     boxes=[
                         (CONTRACT_APP_ID, app_box_name(SELLER_B_ADDRESS)),
                         (CONTRACT_APP_ID, cp_box),
                     ])
            pi(f"  settlement {i + 1}/6 ✓")
        except Exception as exc:
            pi(f"  settlement {i + 1} error: {exc}")
        time.sleep(0.3)

    # File 2 disputes against Seller-B (from a fresh attacker wallet)
    p("Filing 2 disputes against Seller-B...")
    attacker_pk, attacker_addr = algo_account.generate_account()
    attacker_signer = AccountTransactionSigner(attacker_pk)
    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2_000

    for i in range(2):
        try:
            atc = AtomicTransactionComposer()
            stake_tx = atxn.PaymentTxn(
                sender=attacker_addr,
                receiver=SELLER_B_ADDRESS,
                amt=20,  # 2× 10 micro stake
                sp=sp,
            )
            atc.add_transaction(TransactionWithSigner(stake_tx, attacker_signer))
            atc.add_method_call(
                app_id=CONTRACT_APP_ID,
                method=DISPUTE_ABI,
                sender=attacker_addr,
                sp=sp,
                signer=attacker_signer,
                method_args=[SELLER_B_ADDRESS, 10],
                boxes=[(CONTRACT_APP_ID, app_box_name(SELLER_B_ADDRESS))],
            )
            atc.execute(algod, 10)
            pi(f"  dispute {i + 1}/2 filed ✓")
        except Exception as exc:
            pi(f"  dispute {i + 1} error: {exc}")
        time.sleep(0.5)

    p("Seller-B seeding complete. Expected score: 28–35, tier: Scout")
    print("  ─── done ───\n")


if __name__ == "__main__":
    main()
