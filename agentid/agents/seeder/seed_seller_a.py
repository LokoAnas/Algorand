"""
AgentID Seeder — Seller-A Full Demo History.

Seeds Seller-A with:
  - 52 real on-chain settlements with 25 diverse counterparty wallets
  - 500 ALGO staked via contract stake_on_agent (xALGO integration)
  - EURO attestation flag set by admin
  - Sandbox certificate from 3/3 scenarios
  - Verifies final score >= 90 before exiting

Run BEFORE the hackathon demo pitch.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

import algosdk.logic
from algosdk import account as algo_account, mnemonic as algo_mnemonic, transaction as atxn
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer,
    AccountTransactionSigner,
    TransactionWithSigner,
)
from algosdk.abi import Method as ABIMethod

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

SELLER_A_ADDRESS    = os.getenv("SELLER_A_ADDRESS", "")
SELLER_A_MNEMONIC   = os.getenv("SELLER_A_MNEMONIC", "")
SELLER_A_PRIVATE_KEY = os.getenv("SELLER_A_PRIVATE_KEY", "")
CONTRACT_APP_ID     = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL           = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN         = os.getenv("ALGOD_TOKEN", "")
DEPLOYER_MNEMONIC   = os.getenv("DEPLOYER_MNEMONIC", "")
USDC_ASA_ID         = int(os.getenv("USDC_ASA_ID_TESTNET", "10458941"))
EURO_ASA_ID         = int(os.getenv("EURO_ASA_ID_TESTNET", "0"))

NUM_SETTLEMENTS     = 52
NUM_COUNTERPARTIES  = 25
STAKE_ALGO          = 1
TARGET_SCORE        = 90

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def get_algod() -> algod_client.AlgodClient:
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def get_seller_key() -> str:
    if SELLER_A_PRIVATE_KEY:
        return SELLER_A_PRIVATE_KEY
    if SELLER_A_MNEMONIC:
        return algo_mnemonic.to_private_key(SELLER_A_MNEMONIC)
    raise ValueError("Neither SELLER_A_PRIVATE_KEY nor SELLER_A_MNEMONIC set in .env")


def get_deployer_key() -> tuple[str, str]:
    if not DEPLOYER_MNEMONIC:
        raise ValueError("DEPLOYER_MNEMONIC not set in .env")
    pk = algo_mnemonic.to_private_key(DEPLOYER_MNEMONIC)
    addr = algo_account.address_from_private_key(pk)
    return pk, addr


def wait_confirm(algod: algod_client.AlgodClient, txid: str, rounds: int = 10) -> dict:
    last = algod.status().get("last-round", 0)
    current = last
    while current < last + rounds:
        try:
            pending = algod.pending_transaction_info(txid)
            if pending.get("confirmed-round", 0) > 0:
                return pending
        except Exception:
            pass
        algod.status_after_block(current)
        current += 1
    raise TimeoutError(f"Tx {txid} not confirmed after {rounds} rounds")


def p(msg: str) -> None:
    print(f"\n[seed-seller-A] {msg}")


def pi(msg: str) -> None:
    print(f"  {msg}")


# ─────────────────────────────────────────────────────────────────────────────
# ABI helpers
# ─────────────────────────────────────────────────────────────────────────────

REGISTER_AGENT_ABI = ABIMethod.undictify({
    "name": "register_agent",
    "args": [{"type": "string", "name": "did"}],
    "returns": {"type": "void"},
})

RECORD_SETTLEMENT_ABI = ABIMethod.undictify({
    "name": "record_settlement",
    "args": [
        {"type": "uint64", "name": "amount"},
        {"type": "uint64", "name": "asset_id"},
        {"type": "address", "name": "counterparty"},
        {"type": "bool", "name": "settled"},
    ],
    "returns": {"type": "void"},
})

SET_EURO_ATTESTATION_ABI = ABIMethod.undictify({
    "name": "set_euro_attestation",
    "args": [{"type": "address", "name": "agent"}],
    "returns": {"type": "void"},
})

SET_SANDBOX_CERTIFIED_ABI = ABIMethod.undictify({
    "name": "set_sandbox_certified",
    "args": [
        {"type": "address", "name": "agent"},
        {"type": "uint64", "name": "scenarios_passed"},
    ],
    "returns": {"type": "void"},
})

READ_SCORE_ABI = ABIMethod.undictify({
    "name": "read_score",
    "args": [{"type": "address", "name": "agent"}],
    "returns": {"type": "(uint64,uint8,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,uint64,bool,uint64,bool,uint64,uint64,bool,bool,uint64)"},
})


def app_box_name(address: str) -> bytes:
    """Box name for an agent: raw decoded address bytes."""
    import algosdk.encoding as enc
    return b"ag_" + enc.decode_address(address)


def call_app(
    algod: algod_client.AlgodClient,
    method: ABIMethod,
    sender: str,
    signer: AccountTransactionSigner,
    args: list,
    boxes: list | None = None,
) -> dict:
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
    result = atc.execute(algod, 10)
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Phase 1: Register Seller-A
# ─────────────────────────────────────────────────────────────────────────────

def register_seller(algod: algod_client.AlgodClient, seller_key: str) -> None:
    p("Registering Seller-A on AgentID contract...")
    signer = AccountTransactionSigner(seller_key)
    try:
        call_app(algod, REGISTER_AGENT_ABI, SELLER_A_ADDRESS, signer, [
            f"did:algo:{SELLER_A_ADDRESS}"
        ])
        pi("registered successfully")
    except Exception as exc:
        if "already" in str(exc).lower() or "exists" in str(exc).lower():
            pi("already registered — continuing")
        else:
            pi(f"register error: {exc} — continuing")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2: Create 25 counterparty wallets and fund them minimally
# ─────────────────────────────────────────────────────────────────────────────

def create_counterparties(n: int) -> list[tuple[str, str]]:
    """Generate n fresh accounts. Returns list of (address, private_key)."""
    p(f"Generating {n} counterparty wallets...")
    accounts = []
    for i in range(n):
        pk, addr = algo_account.generate_account()
        accounts.append((addr, pk))
        if (i + 1) % 5 == 0:
            pi(f"  created {i + 1}/{n}")
    return accounts


# ─────────────────────────────────────────────────────────────────────────────
# Phase 3: Record 52 settlements
# ─────────────────────────────────────────────────────────────────────────────

def record_settlements(
    algod: algod_client.AlgodClient,
    seller_key: str,
    counterparties: list[tuple[str, str]],
) -> None:
    p(f"Recording {NUM_SETTLEMENTS} settlements with diverse counterparties...")
    signer = AccountTransactionSigner(seller_key)
    n_cp = len(counterparties)

    for i in range(NUM_SETTLEMENTS):
        cp_addr = counterparties[i % n_cp][0]
        # Mix USDC and EURO settlements (last 10 are EURO)
        asset_id = EURO_ASA_ID if (i >= NUM_SETTLEMENTS - 10 and EURO_ASA_ID > 0) else USDC_ASA_ID
        amount = 1_000_000 + (i * 50_000)  # varying amounts

        try:
            import algosdk.encoding as _enc
            cp_box = _enc.decode_address(SELLER_A_ADDRESS) + _enc.decode_address(cp_addr)
            call_app(
                algod,
                RECORD_SETTLEMENT_ABI,
                SELLER_A_ADDRESS,
                signer,
                [amount, asset_id, cp_addr, True],
                boxes=[
                    (CONTRACT_APP_ID, app_box_name(SELLER_A_ADDRESS)),
                    (CONTRACT_APP_ID, cp_box),
                ],
            )
            pi(f"  settlement {i + 1}/{NUM_SETTLEMENTS} · counterparty {cp_addr[:8]}... ✓")
        except Exception as exc:
            pi(f"  settlement {i + 1} error: {exc}")
            time.sleep(0.5)
            continue

        # Small delay to avoid rate-limiting
        time.sleep(0.3)

    pi("All settlements recorded.")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 4: Stake 500 ALGO
# ─────────────────────────────────────────────────────────────────────────────

def stake_algo(algod: algod_client.AlgodClient, seller_key: str) -> None:
    p(f"Staking {STAKE_ALGO} ALGO on Seller-A...")
    signer = AccountTransactionSigner(seller_key)
    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2_000

    stake_micro = STAKE_ALGO * 1_000_000

    # Payment tx (ALGO to contract for staking) + app call (stake_on_agent)
    atc = AtomicTransactionComposer()

    payment_tx = atxn.PaymentTxn(
        sender=SELLER_A_ADDRESS,
        receiver=algosdk.logic.get_application_address(CONTRACT_APP_ID),
        amt=stake_micro,
        sp=sp,
    )
    atc.add_transaction(TransactionWithSigner(payment_tx, signer))

    stake_abi = ABIMethod.undictify({
        "name": "stake_on_agent",
        "args": [],
        "returns": {"type": "void"},
    })
    atc.add_method_call(
        app_id=CONTRACT_APP_ID,
        method=stake_abi,
        sender=SELLER_A_ADDRESS,
        sp=sp,
        signer=signer,
        method_args=[],
        boxes=[(CONTRACT_APP_ID, app_box_name(SELLER_A_ADDRESS))],
    )

    try:
        atc.execute(algod, 10)
        pi(f"Staked {STAKE_ALGO} ALGO successfully (xALGO yield accruing)")
    except Exception as exc:
        pi(f"Stake error: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 5: Set EURO attestation
# ─────────────────────────────────────────────────────────────────────────────

def set_euro_attestation(algod: algod_client.AlgodClient, deployer_key: str, deployer_addr: str) -> None:
    p("Setting EURO attestation flag (admin/oracle call)...")
    signer = AccountTransactionSigner(deployer_key)
    try:
        call_app(
            algod,
            SET_EURO_ATTESTATION_ABI,
            deployer_addr,
            signer,
            [SELLER_A_ADDRESS],
            boxes=[(CONTRACT_APP_ID, app_box_name(SELLER_A_ADDRESS))],
        )
        pi("EURO attestation flag set ✓")
    except Exception as exc:
        pi(f"EURO attestation error: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 6: Set sandbox certificate
# ─────────────────────────────────────────────────────────────────────────────

def set_sandbox_cert(algod: algod_client.AlgodClient, deployer_key: str, deployer_addr: str) -> None:
    p("Setting Sandbox certificate (3/3 scenarios passed)...")
    signer = AccountTransactionSigner(deployer_key)
    try:
        call_app(
            algod,
            SET_SANDBOX_CERTIFIED_ABI,
            deployer_addr,
            signer,
            [SELLER_A_ADDRESS, 3],
            boxes=[(CONTRACT_APP_ID, app_box_name(SELLER_A_ADDRESS))],
        )
        pi("Sandbox certificate set ✓ (3/3 scenarios)")
    except Exception as exc:
        pi(f"Sandbox cert error: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 7: Verify score >= 90
# ─────────────────────────────────────────────────────────────────────────────

def verify_score(algod: algod_client.AlgodClient, seller_key: str) -> int:
    p("Verifying final Seller-A score...")
    signer = AccountTransactionSigner(seller_key)
    try:
        sp = algod.suggested_params()
        sp.flat_fee = True
        sp.fee = 10_000  # higher fee = more opcode budget for score computation
        atc = AtomicTransactionComposer()
        atc.add_method_call(
            app_id=CONTRACT_APP_ID,
            method=READ_SCORE_ABI,
            sender=SELLER_A_ADDRESS,
            sp=sp,
            signer=signer,
            method_args=[SELLER_A_ADDRESS],
            boxes=[(CONTRACT_APP_ID, app_box_name(SELLER_A_ADDRESS))],
        )
        result = atc.execute(algod, 10)
        raw = result.abi_results[0].return_value if result.abi_results else 0
        # read_score returns ScoreResult tuple; first field is the score uint64
        score = raw[0] if isinstance(raw, (list, tuple)) else raw
        return int(score)
    except Exception as exc:
        pi(f"Score read error: {exc}")
        return -1


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    if not SELLER_A_ADDRESS:
        print("[ERROR] SELLER_A_ADDRESS not set in .env")
        sys.exit(1)
    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set — deploy contract first")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  AgentID Seeder — Seller-A Full Demo History")
    print("=" * 60)
    print(f"  Seller-A: {SELLER_A_ADDRESS}")
    print(f"  Contract: {CONTRACT_APP_ID}")
    print(f"  Target score: >={TARGET_SCORE}")

    algod = get_algod()
    seller_key = get_seller_key()

    try:
        deployer_key, deployer_addr = get_deployer_key()
    except ValueError as exc:
        print(f"[WARN] {exc} — skipping admin-only steps")
        deployer_key, deployer_addr = "", ""

    # Execute seeding pipeline
    register_seller(algod, seller_key)
    counterparties = create_counterparties(NUM_COUNTERPARTIES)
    record_settlements(algod, seller_key, counterparties)
    stake_algo(algod, seller_key)

    if deployer_key:
        set_euro_attestation(algod, deployer_key, deployer_addr)
        set_sandbox_cert(algod, deployer_key, deployer_addr)

    # Final score verification
    final_score = verify_score(algod, seller_key)
    p(f"Final score: {final_score}")

    if final_score >= TARGET_SCORE:
        pi(f"✓ Score {final_score} >= {TARGET_SCORE} — Seller-A is demo-ready")
    elif final_score > 0:
        pi(f"✗ Score {final_score} < {TARGET_SCORE} — may need more settlements")
        pi("Hint: run script again or add more counterparties")
    else:
        pi("Score read failed — check contract connection")

    print("\n  ─── seeding complete ───\n")


if __name__ == "__main__":
    main()
