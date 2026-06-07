"""Middleware configuration — loads .env and exposes typed Settings."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Algorand
    algod_url: str = Field(default="https://testnet-api.algonode.cloud", alias="ALGOD_URL")
    algod_token: str = Field(default="", alias="ALGOD_TOKEN")
    algod_url_fallback: str = Field(default="https://testnet-api.algonode.cloud", alias="ALGOD_URL_FALLBACK")
    network: str = Field(default="testnet", alias="NETWORK")

    # Contract
    contract_app_id: int = Field(default=0, alias="CONTRACT_APP_ID")
    contract_app_address: str = Field(default="", alias="CONTRACT_APP_ADDRESS")

    # Wallet (middleware receiver)
    avm_address: str = Field(default="", alias="AVM_ADDRESS")
    algorand_private_key: str = Field(default="", alias="ALGORAND_PRIVATE_KEY")
    deployer_mnemonic: str = Field(default="", alias="DEPLOYER_MNEMONIC")

    # x402 Facilitator
    facilitator_url: str = Field(
        default="https://facilitator.goplausible.xyz",
        alias="FACILITATOR_URL",
    )

    # ASA IDs (testnet)
    usdc_asa_id: int = Field(default=10458941, alias="USDC_ASA_ID_TESTNET")
    euro_asa_id: int = Field(default=0, alias="EURO_ASA_ID_TESTNET")  # get from Quantoz at hackathon
    # Folks Finance xALGO: consensus contract app ID and the xALGO token ASA ID are different
    xalgo_app_id: int = Field(default=730430673, alias="XALGO_APP_ID_TESTNET")   # consensus contract
    xalgo_asa_id: int = Field(default=730430700, alias="XALGO_ASA_ID_TESTNET")   # xALGO token ASA

    # Quantoz — mainnet EURD payments (mainnet-only; no testnet support)
    # Address provided by Quantoz at the hackathon.
    # When empty, the EURD payment route is registered but payments route to avm_address.
    quantoz_address: str = Field(default="", alias="QUANTOZ_ADDRESS")

    # Quantoz-hosted x402 facilitator for mainnet EURD settlements
    quantoz_facilitator_url: str = Field(
        default="https://x402algo.ai.quantozpay.com",
        alias="QUANTOZ_FACILITATOR_URL",
    )

    # Seller endpoint (for demo)
    seller_endpoint: str = Field(default="http://localhost:8001", alias="SELLER_ENDPOINT")

    # Project stake override: shown when stake_on_agent hasn't been called on testnet
    # (the xALGO inner-tx uses a raw method name; the deployed contract can't be updated)
    project_stake_algo: float = Field(default=0.0, alias="PROJECT_STAKE_ALGO")

    # Buyer credentials (for x402 trigger from UI)
    buyer_private_key: str = Field(default="", alias="BUYER_PRIVATE_KEY")

    # Scoring thresholds
    default_score_floor: int = Field(default=60, alias="DEFAULT_SCORE_FLOOR")
    staleness_window_blocks: int = Field(default=100, alias="STALENESS_WINDOW_BLOCKS")

    # Service ports
    middleware_port: int = Field(default=8000, alias="MIDDLEWARE_PORT")

    model_config = {
        "env_file": [
            str(Path(__file__).parent.parent / ".env"),
            str(Path(__file__).parent / ".env"),
        ],
        "populate_by_name": True,
        "extra": "ignore",
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()
