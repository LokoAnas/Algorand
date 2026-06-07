"""Deploy AgentID contract to Algorand testnet and write App ID to .env files."""

import base64
import os
import sys
from pathlib import Path

from algosdk import account, mnemonic, transaction as atxn
from algosdk.abi import Method
from algosdk.atomic_transaction_composer import (
    AccountTransactionSigner,
    AtomicTransactionComposer,
    TransactionWithSigner,
)
from algosdk.v2client import algod as algod_client

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = CONTRACTS_DIR / "artifacts"

APPROVAL_TEAL = ARTIFACTS_DIR / "AgentIDContract.approval.teal"
CLEAR_TEAL = ARTIFACTS_DIR / "AgentIDContract.clear.teal"

BOOTSTRAP_SIG = "bootstrap(address,address)void"


def load_env(path: Path, skip_empty: bool = False) -> dict[str, str]:
    env: dict[str, str] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                val = v.strip()
                if skip_empty and not val:
                    continue
                env[k.strip()] = val
    return env


def write_env_value(path: Path, key: str, value: str) -> None:
    lines = []
    updated = False
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip().startswith(f"{key}="):
                lines.append(f"{key}={value}")
                updated = True
            else:
                lines.append(line)
    if not updated:
        lines.append(f"{key}={value}")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    env: dict[str, str] = {}
    env.update(load_env(ROOT / ".env", skip_empty=True))
    env.update(load_env(ROOT / "middleware" / ".env", skip_empty=True))
    # contracts/.env takes highest precedence
    env.update(load_env(CONTRACTS_DIR / ".env", skip_empty=True))

    deployer_mnemonic = env.get("DEPLOYER_MNEMONIC") or os.environ.get("DEPLOYER_MNEMONIC", "")

    if deployer_mnemonic:
        deployer_key = mnemonic.to_private_key(deployer_mnemonic)
        deployer_address = account.address_from_private_key(deployer_key)
        print(f"Deployer (from mnemonic): {deployer_address}")
    else:
        # Generate fresh deployer account
        deployer_key, deployer_address = account.generate_account()
        deployer_mnemonic_out = mnemonic.from_private_key(deployer_key)
        print("No DEPLOYER_MNEMONIC found — generated fresh deployer account.")
        print(f"\n  Address : {deployer_address}")
        print(f"  Mnemonic: {deployer_mnemonic_out}")
        print(f"\n  Fund this address at https://bank.testnet.algorand.network")
        print("  Then set DEPLOYER_MNEMONIC in contracts/.env and re-run.")
        print("\n  Or export DEPLOYER_MNEMONIC='...' and re-run immediately after funding.")
        sys.exit(0)

    algod_url = env.get("ALGOD_URL", "https://testnet-api.algonode.cloud")
    algod_token = env.get("ALGOD_TOKEN", "")

    algod = algod_client.AlgodClient(algod_token, algod_url)
    try:
        algod.health()
    except Exception:
        algod = algod_client.AlgodClient("", "https://testnet-api.algonode.cloud")

    info = algod.account_info(deployer_address)
    balance_algo = info["amount"] / 1_000_000
    print(f"Balance: {balance_algo:.3f} ALGO")
    if balance_algo < 1.0:
        print("ERROR: Insufficient balance. Fund from https://bank.testnet.algorand.network")
        sys.exit(1)

    if not APPROVAL_TEAL.exists() or not CLEAR_TEAL.exists():
        print(f"ERROR: Compiled artifacts not found in {ARTIFACTS_DIR}")
        print("Run from contracts/: algokit compile python agentid.py --out-dir artifacts")
        sys.exit(1)

    compiled_approval = algod.compile(APPROVAL_TEAL.read_text())
    compiled_clear = algod.compile(CLEAR_TEAL.read_text())
    approval_bytes = base64.b64decode(compiled_approval["result"])
    clear_bytes = base64.b64decode(compiled_clear["result"])

    sp = algod.suggested_params()
    sp.flat_fee = True
    sp.fee = 1000

    euro_oracle = env.get("EURO_ORACLE_ADDRESS", deployer_address)
    sandbox_auth = env.get("SANDBOX_AUTHORITY_ADDRESS", deployer_address)

    signer = AccountTransactionSigner(deployer_key)

    # ABI-encode bootstrap args (arc4.Address = raw 32-byte decoded address)
    from algosdk import encoding as algo_encoding
    bootstrap_method = Method.from_signature(BOOTSTRAP_SIG)
    oracle_bytes = algo_encoding.decode_address(euro_oracle)
    auth_bytes = algo_encoding.decode_address(sandbox_auth)
    app_args = [bootstrap_method.get_selector(), oracle_bytes, auth_bytes]

    # Create + call bootstrap in one transaction
    extra_pages = max(0, (len(approval_bytes) - 1) // 2048)
    create_txn = atxn.ApplicationCreateTxn(
        sender=deployer_address,
        sp=sp,
        on_complete=atxn.OnComplete.NoOpOC,
        approval_program=approval_bytes,
        clear_program=clear_bytes,
        global_schema=atxn.StateSchema(num_uints=10, num_byte_slices=10),
        local_schema=atxn.StateSchema(num_uints=0, num_byte_slices=0),
        extra_pages=extra_pages,
        app_args=app_args,
    )

    print("Deploying AgentID contract (create + bootstrap in one tx)...")
    signed_create = create_txn.sign(deployer_key)
    txid = algod.send_transaction(signed_create)
    result = atxn.wait_for_confirmation(algod, txid, 4)
    app_id: int = result["application-index"]
    from algosdk.logic import get_application_address
    app_address = get_application_address(app_id)
    print(f"App deployed: ID={app_id}  address={app_address}")

    # Fund app with MBR headroom for boxes
    sp2 = algod.suggested_params()
    fund_txn = atxn.PaymentTxn(
        sender=deployer_address,
        receiver=app_address,
        amt=500_000,
        sp=sp2,
    )
    signed_fund = fund_txn.sign(deployer_key)
    txid2 = algod.send_transaction(signed_fund)
    atxn.wait_for_confirmation(algod, txid2, 4)
    print("App funded (0.5 ALGO for box MBR)")

    print(f"\n✓ App ID        : {app_id}")
    print(f"  App address   : {app_address}")
    print(f"  Lora explorer : https://lora.algokit.io/testnet/application/{app_id}")

    # Write App ID to all relevant .env files
    env_paths = [
        ROOT / ".env",
        CONTRACTS_DIR / ".env",
        ROOT / "middleware" / ".env",
        ROOT / "agents" / "buyer" / ".env",
        ROOT / "agents" / "seller" / ".env",
        ROOT / "agents" / "attacker" / ".env",
        ROOT / "agents" / "seeder" / ".env",
        ROOT / "ui" / ".env",
    ]
    for p in env_paths:
        if p.parent.exists():
            write_env_value(p, "CONTRACT_APP_ID", str(app_id))
            write_env_value(p, "CONTRACT_APP_ADDRESS", app_address)
            if "VITE_" in p.read_text() if p.exists() else False:
                write_env_value(p, "VITE_APP_ID", str(app_id))
                write_env_value(p, "VITE_CONTRACT_APP_ID", str(app_id))

    print(f"\n✓ CONTRACT_APP_ID={app_id} written to all .env files")


if __name__ == "__main__":
    main()
