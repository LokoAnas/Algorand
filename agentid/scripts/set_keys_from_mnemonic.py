"""
Derive private keys from mnemonics and write them into .env files.
Run interactively — never paste mnemonics into chat.
"""
from __future__ import annotations
import getpass
from pathlib import Path
from algosdk import mnemonic as algo_mnemonic, account

ROOT = Path(__file__).parent.parent


def update_env_key(env_path: Path, key: str, value: str) -> None:
    lines = env_path.read_text().splitlines()
    updated = False
    new_lines = []
    for line in lines:
        if line.startswith(f"{key}="):
            new_lines.append(f"{key}={value}")
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.append(f"{key}={value}")
    env_path.write_text("\n".join(new_lines) + "\n")
    print(f"  ✓ wrote {key} → {env_path.relative_to(ROOT)}")


def derive(label: str) -> tuple[str, str]:
    mn = getpass.getpass(f"Enter {label} mnemonic (hidden): ").strip()
    pk = algo_mnemonic.to_private_key(mn)
    addr = account.address_from_private_key(pk)
    print(f"  → address: {addr}")
    return pk, addr


def main():
    print("\n=== AgentID — Set Keys from Mnemonic ===\n")

    # Seller
    print("SELLER:")
    seller_pk, seller_addr = derive("Seller")
    seller_env = ROOT / "agents" / "seller" / ".env"
    update_env_key(seller_env, "SELLER_PRIVATE_KEY", seller_pk)
    update_env_key(seller_env, "SELLER_ADDRESS", seller_addr)

    # Also update middleware AVM_ADDRESS to match seller (it's the payment receiver)
    middleware_env = ROOT / "middleware" / ".env"
    update_env_key(middleware_env, "AVM_ADDRESS", seller_addr)

    print("\nBUYER:")
    buyer_pk, buyer_addr = derive("Buyer")
    buyer_env = ROOT / "agents" / "buyer" / ".env"
    update_env_key(buyer_env, "BUYER_PRIVATE_KEY", buyer_pk)
    update_env_key(buyer_env, "BUYER_ADDRESS", buyer_addr)

    print("\nDone. Restart containers: docker compose up -d --build")


if __name__ == "__main__":
    main()
