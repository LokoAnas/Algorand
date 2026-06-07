"""ASA IDs and network asset configuration."""

from config import get_settings

USDC_ASA_TESTNET = 10458941
USDC_ASA_MAINNET = 31566704

# Quantoz EURD (Electronic Money Token, MiCA-regulated)
# Testnet: no public ASA — must be obtained from Quantoz at the hackathon.
# Set EURO_ASA_ID_TESTNET in .env once Quantoz provides it.
# Mainnet ASA confirmed: https://www.quantoz.com/products/eurd
EURO_ASA_TESTNET = 0          # set via EURO_ASA_ID_TESTNET env var
EURO_ASA_MAINNET = 1221682136  # EURD mainnet ASA ID


def get_usdc_asa_id() -> int:
    s = get_settings()
    return s.usdc_asa_id or USDC_ASA_TESTNET


def get_euro_asa_id() -> int:
    s = get_settings()
    return s.euro_asa_id or EURO_ASA_TESTNET


ASSET_NAMES = {
    USDC_ASA_TESTNET: "USDC",
    USDC_ASA_MAINNET: "USDC",
    EURO_ASA_MAINNET: "EURD",
}


def asset_name(asa_id: int) -> str:
    return ASSET_NAMES.get(asa_id, f"ASA-{asa_id}")
