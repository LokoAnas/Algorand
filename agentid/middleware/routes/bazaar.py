"""Bazaar discovery extension — registers AgentID as a discoverable resource."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from config import get_settings

router = APIRouter()

_TESTNET_CAIP2 = "algorand:SGO1GKSzyE7IEPItTxCByw9x8FmnrCDexi9/cOUJOiI="
_MAINNET_CAIP2 = "algorand:wGHE2Pwdvd7S12BL5FaOP20EGYesN73ktiC1qzkkit8="

_COMMON_PARAMS = {
    "agent": {
        "type": "string",
        "description": "58-character Algorand agent address",
        "required": True,
    }
}

_COMMON_RESPONSE_SCHEMA = {
    "score": "integer 0-100",
    "tier": "string (Scout/Reliable/Trusted/Verified/Elite)",
    "signals": "5-signal breakdown",
    "attestations": "EURO, Sandbox, Genesis flags",
}

_COMMON_HEADERS = {
    "X-AgentID-Score": "Agent trust score 0-100",
    "X-AgentID-Tier": "Tier name",
    "X-AgentID-Fee-Rate": "Applicable fee rate",
    "X-AgentID-EURO-Attested": "Quantoz EURD attestation flag",
    "X-AgentID-Sandbox-Certified": "Reputation Sandbox certificate",
}


@router.get("/.well-known/x402")
async def bazaar_discovery() -> JSONResponse:
    """
    x402 service discovery manifest (v2-compatible).
    Lists all payment-gated resources with their accepted payment assets.
    """
    s = get_settings()

    resources = [
        {
            "path": "/api/trust/query",
            "method": "GET",
            "description": "Query trust score for any Algorand agent address — pay with USDC",
            "scheme": "exact",
            "network": _TESTNET_CAIP2,
            "price": "$0.01",
            "asset": "USDC",
            "asset_id": s.usdc_asa_id,
            "parameters": _COMMON_PARAMS,
            "response_schema": _COMMON_RESPONSE_SCHEMA,
            "headers": _COMMON_HEADERS,
        },
    ]

    eurd_configured = bool(s.euro_asa_id and s.quantoz_address)
    eurd_pay_to = s.quantoz_address or s.avm_address

    if s.euro_asa_id:
        resources.append({
            "path": "/api/trust/query/euro",
            "method": "GET",
            "description": "Query trust score — pay with Quantoz EURD (MiCA-regulated euro token, Algorand mainnet)",
            "scheme": "exact",
            "network": _MAINNET_CAIP2,
            "network_label": "Algorand Mainnet",
            "price": "€0.01",
            "asset": "EURD",
            "asset_id": s.euro_asa_id,
            "pay_to": eurd_pay_to or None,
            "facilitator": s.quantoz_facilitator_url,
            "parameters": _COMMON_PARAMS,
            "response_schema": _COMMON_RESPONSE_SCHEMA,
            "headers": _COMMON_HEADERS,
            "configured": eurd_configured,
            "note": (
                "Mainnet-only. Sender must be KYC-whitelisted by Quantoz. "
                "Set QUANTOZ_ADDRESS in middleware .env to activate."
            ) if not eurd_configured else (
                "Mainnet-only. Pay with EURD via Quantoz-hosted x402 facilitator."
            ),
        })

    payment_modes = {
        "usdc": {
            "network": "testnet",
            "network_label": "Algorand Testnet",
            "caip2": _TESTNET_CAIP2,
            "asset": "USDC",
            "asset_id": s.usdc_asa_id,
            "decimals": 6,
            "price": "$0.01",
            "endpoint": "/api/trust/query",
            "facilitator": s.facilitator_url,
            "ready": bool(s.avm_address),
        },
        "eurd": {
            "network": "mainnet",
            "network_label": "Algorand Mainnet",
            "caip2": _MAINNET_CAIP2,
            "asset": "EURD",
            "asset_id": s.euro_asa_id,
            "decimals": 2,
            "price": "€0.01",
            "endpoint": "/api/trust/query/euro",
            "facilitator": s.quantoz_facilitator_url,
            "ready": eurd_configured,
            "quantoz_address": eurd_pay_to or None,
        },
    }

    return JSONResponse({
        "x402Version": 2,
        "name": "AgentID Trust Score API",
        "description": "Proof-of-Excellence reputation scores for AI agents on Algorand",
        "version": "1.0.0",
        "discoverable": True,
        "resources": resources,
        "payment_modes": payment_modes,
        "facilitator": s.facilitator_url,
        "contract_app_id": s.contract_app_id,
        "network": s.network,
        "links": {
            "github": "https://github.com/agentid/agentid",
            "docs": "https://docs.agentid.xyz",
        },
    })
