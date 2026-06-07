"""Transaction signer loaded from env — used for atomic group submission."""

from __future__ import annotations

from algosdk import account, mnemonic
from algosdk.atomic_transaction_composer import AccountTransactionSigner

from config import get_settings


def get_signer() -> tuple[str, AccountTransactionSigner]:
    """Return (address, AccountTransactionSigner) from env config."""
    s = get_settings()

    if s.algorand_private_key:
        private_key = s.algorand_private_key
    elif s.deployer_mnemonic:
        private_key = mnemonic.to_private_key(s.deployer_mnemonic)
    else:
        raise RuntimeError("No signing key available. Set ALGORAND_PRIVATE_KEY or DEPLOYER_MNEMONIC.")

    address = account.address_from_private_key(private_key)
    signer = AccountTransactionSigner(private_key)
    return address, signer
