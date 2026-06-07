"""Minimal script: fund Seller-A if needed, then stake 1 ALGO on AgentID contract."""
from __future__ import annotations
import os, sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

import algosdk.logic
from algosdk import account as algo_account, mnemonic as algo_mnemonic, transaction as atxn, encoding as enc
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer, AccountTransactionSigner, TransactionWithSigner,
)
from algosdk.abi import Method as ABIMethod

SELLER_A_ADDRESS    = os.getenv("SELLER_A_ADDRESS", "")
SELLER_A_PRIVATE_KEY = os.getenv("SELLER_A_PRIVATE_KEY", "")
SELLER_A_MNEMONIC   = os.getenv("SELLER_A_MNEMONIC", "")
DEPLOYER_MNEMONIC   = os.getenv("DEPLOYER_MNEMONIC", "")
CONTRACT_APP_ID     = int(os.getenv("CONTRACT_APP_ID", "764052879"))
ALGOD_URL           = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN         = os.getenv("ALGOD_TOKEN", "")
STAKE_ALGO          = 1  # microALGO = 1_000_000
FUND_AMOUNT_ALGO    = 2  # how much deployer sends to Seller-A if balance is low

algod = algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def seller_key() -> str:
    if SELLER_A_PRIVATE_KEY:
        return SELLER_A_PRIVATE_KEY
    return algo_mnemonic.to_private_key(SELLER_A_MNEMONIC)


def deployer_key_addr() -> tuple[str, str]:
    pk = algo_mnemonic.to_private_key(DEPLOYER_MNEMONIC)
    return pk, algo_account.address_from_private_key(pk)


def wait(txid: str) -> None:
    last = algod.status().get("last-round", 0)
    for _ in range(12):
        p = algod.pending_transaction_info(txid)
        if p.get("confirmed-round", 0) > 0:
            print(f"  confirmed round {p['confirmed-round']}")
            return
        algod.status_after_block(last)
        last += 1
    raise TimeoutError(f"tx {txid} not confirmed")


def box_name(addr: str) -> bytes:
    return b"ag_" + enc.decode_address(addr)


# ── Step 1: check Seller-A balance ───────────────────────────────────────────
info = algod.account_info(SELLER_A_ADDRESS)
balance_micro = info.get("amount", 0)
print(f"Seller-A balance: {balance_micro / 1e6:.4f} ALGO")

needed = (STAKE_ALGO + 1) * 1_000_000  # stake + 1 ALGO buffer for fees/min balance

if balance_micro < needed:
    print(f"Balance too low — funding {FUND_AMOUNT_ALGO} ALGO from deployer...")
    dep_pk, dep_addr = deployer_key_addr()
    dep_info = algod.account_info(dep_addr)
    print(f"Deployer balance: {dep_info['amount'] / 1e6:.4f} ALGO")

    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 1_000

    fund_tx = atxn.PaymentTxn(
        sender=dep_addr,
        receiver=SELLER_A_ADDRESS,
        amt=FUND_AMOUNT_ALGO * 1_000_000,
        sp=sp,
    )
    signed = fund_tx.sign(dep_pk)
    txid = algod.send_transaction(signed)
    print(f"Fund tx: {txid}")
    wait(txid)
    balance_micro = algod.account_info(SELLER_A_ADDRESS).get("amount", 0)
    print(f"Seller-A new balance: {balance_micro / 1e6:.4f} ALGO")
else:
    print("Balance sufficient — no funding needed")

# ── Step 2: stake_on_agent ────────────────────────────────────────────────────
print(f"\nCalling stake_on_agent with {STAKE_ALGO} ALGO...")
sk = seller_key()
signer = AccountTransactionSigner(sk)
sp = algod.suggested_params()
sp.flat_fee = True
sp.fee = 2_000

stake_micro = STAKE_ALGO * 1_000_000
app_addr = algosdk.logic.get_application_address(CONTRACT_APP_ID)
print(f"  contract app address: {app_addr}")

payment_tx = atxn.PaymentTxn(
    sender=SELLER_A_ADDRESS,
    receiver=app_addr,
    amt=stake_micro,
    sp=sp,
)

stake_abi = ABIMethod.undictify({
    "name": "stake_on_agent",
    "args": [],
    "returns": {"type": "void"},
})

atc = AtomicTransactionComposer()
atc.add_transaction(TransactionWithSigner(payment_tx, signer))
XALGO_APP_ID = 730430673  # Folks Finance xALGO contract on testnet
atc.add_method_call(
    app_id=CONTRACT_APP_ID,
    method=stake_abi,
    sender=SELLER_A_ADDRESS,
    sp=sp,
    signer=signer,
    method_args=[],
    boxes=[(CONTRACT_APP_ID, box_name(SELLER_A_ADDRESS))],
    foreign_apps=[XALGO_APP_ID],
)

result = atc.execute(algod, 10)
print(f"  stake_on_agent confirmed: round {result.confirmed_round}")
print(f"  txids: {result.tx_ids}")
print("\nDone — Seller-A stake recorded on contract.")
