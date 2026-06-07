"""
AgentID — Emergency Testnet Reset.

Clears all demo agent box storage entries and re-initialises the contract.
Use ONLY if demo state gets corrupted mid-hackathon.

WARNING: This will delete all on-chain score history.
Must confirm with 'yes' prompt before executing.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from algosdk import mnemonic as algo_mnemonic, account as algo_account
from algosdk.v2client import algod as algod_client
from algosdk.atomic_transaction_composer import AtomicTransactionComposer, AccountTransactionSigner
from algosdk.abi import Method as ABIMethod

CONTRACT_APP_ID   = int(os.getenv("CONTRACT_APP_ID", "0"))
ALGOD_URL         = os.getenv("ALGOD_URL", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN       = os.getenv("ALGOD_TOKEN", "")
DEPLOYER_MNEMONIC = os.getenv("DEPLOYER_MNEMONIC", "")
SELLER_A_ADDRESS  = os.getenv("SELLER_A_ADDRESS", "")
SELLER_B_ADDRESS  = os.getenv("SELLER_B_ADDRESS", "")
BUYER_ADDRESS     = os.getenv("BUYER_ADDRESS", "")
GENESIS_ADDRESS_1 = os.getenv("GENESIS_ADDRESS_1", "")
GENESIS_ADDRESS_2 = os.getenv("GENESIS_ADDRESS_2", "")
GENESIS_ADDRESS_3 = os.getenv("GENESIS_ADDRESS_3", "")


def get_algod():
    return algod_client.AlgodClient(ALGOD_TOKEN, ALGOD_URL)


def clear_agent_box(algod, deployer_addr, deployer_signer, agent_address: str) -> None:
    """Clear an agent's box storage by calling a reset method on the contract."""
    import algosdk.encoding as enc
    box_name = enc.decode_address(agent_address)

    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 2_000

    # Use admin_clear_agent if it exists in the contract
    clear_abi = ABIMethod({
        "name": "admin_clear_agent",
        "args": [{"type": "address", "name": "agent"}],
        "returns": {"type": "void"},
    })

    try:
        atc = AtomicTransactionComposer()
        atc.add_method_call(
            app_id=CONTRACT_APP_ID,
            method=clear_abi,
            sender=deployer_addr,
            sp=sp,
            signer=deployer_signer,
            method_args=[agent_address],
            boxes=[(CONTRACT_APP_ID, box_name)],
        )
        atc.execute(algod, 10)
        print(f"  ✓ cleared {agent_address[:12]}...")
    except Exception as exc:
        print(f"  ✗ clear failed for {agent_address[:12]}...: {exc}")


def main() -> None:
    print("\n" + "=" * 60)
    print("  AgentID — EMERGENCY TESTNET RESET")
    print("=" * 60)
    print("\n  WARNING: This will DELETE all on-chain score history.")
    print("  Use only if demo state is corrupted.\n")

    if CONTRACT_APP_ID == 0:
        print("[ERROR] CONTRACT_APP_ID not set")
        sys.exit(1)
    if not DEPLOYER_MNEMONIC:
        print("[ERROR] DEPLOYER_MNEMONIC not set")
        sys.exit(1)

    confirm = input("  Type 'yes' to confirm reset: ").strip().lower()
    if confirm != "yes":
        print("  Aborted.")
        sys.exit(0)

    algod = get_algod()
    deployer_key  = algo_mnemonic.to_private_key(DEPLOYER_MNEMONIC)
    deployer_addr = algo_account.address_from_private_key(deployer_key)
    signer        = AccountTransactionSigner(deployer_key)

    agents_to_clear = [
        addr for addr in [
            SELLER_A_ADDRESS, SELLER_B_ADDRESS, BUYER_ADDRESS,
            GENESIS_ADDRESS_1, GENESIS_ADDRESS_2, GENESIS_ADDRESS_3,
        ] if addr
    ]

    print(f"\n  Clearing {len(agents_to_clear)} agent records...")
    for addr in agents_to_clear:
        clear_agent_box(algod, deployer_addr, signer, addr)

    print("\n  Reset complete.")
    print("  Next: run 'make seed' to re-seed demo agents.")
    print("\n  ─── reset complete ───\n")


if __name__ == "__main__":
    main()
