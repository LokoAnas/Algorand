"""Call genesis_initialize() on the deployed contract with founding cohort addresses."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS_DIR = Path(__file__).resolve().parent.parent


def load_env(*paths) -> dict[str, str]:
    env = {}
    for path in paths:
        p = Path(path)
        if p.exists():
            for line in p.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env


def main() -> None:
    env = load_env(ROOT / ".env", CONTRACTS_DIR / ".env")

    app_id = int(env.get("CONTRACT_APP_ID", "0"))
    if not app_id:
        print("ERROR: CONTRACT_APP_ID not set. Run deploy_testnet.py first.")
        sys.exit(1)

    deployer_mnemonic = env.get("DEPLOYER_MNEMONIC", "")
    if not deployer_mnemonic:
        print("ERROR: DEPLOYER_MNEMONIC not set.")
        sys.exit(1)

    member1 = env.get("GENESIS_ADDRESS_1", "")
    member2 = env.get("GENESIS_ADDRESS_2", "")
    member3 = env.get("GENESIS_ADDRESS_3", "")

    if not all([member1, member2, member3]):
        print("ERROR: GENESIS_ADDRESS_1/2/3 not set in .env")
        sys.exit(1)

    from algosdk import account, mnemonic as algo_mnemonic
    from algokit_utils import ApplicationClient, AlgorandClient, ApplicationSpecification
    from algosdk.atomic_transaction_composer import AccountTransactionSigner
    import json

    deployer_key = algo_mnemonic.to_private_key(deployer_mnemonic)
    deployer_address = account.address_from_private_key(deployer_key)

    arc32_path = CONTRACTS_DIR / "artifacts" / "AgentID.arc32.json"
    with open(arc32_path) as f:
        app_spec = ApplicationSpecification.from_json(f.read())

    client = AlgorandClient.testnet()
    signer = AccountTransactionSigner(deployer_key)

    app_client = ApplicationClient(
        algod_client=client.algod,
        app_spec=app_spec,
        app_id=app_id,
        signer=signer,
        sender=deployer_address,
    )

    print(f"Calling genesis_initialize on App ID {app_id}...")
    print(f"  Member 1: {member1}")
    print(f"  Member 2: {member2}")
    print(f"  Member 3: {member3}")

    app_client.call(
        call_abi_method="genesis_initialize",
        member1=member1,
        member2=member2,
        member3=member3,
    )

    print("✓ Genesis cohort initialized with Genesis Score 50")
    print("  Scores will decay automatically over ~70 days")


if __name__ == "__main__":
    main()
