"""
Fund wallets and opt into USDC (ASA 10458941) on Algorand testnet.
Uses httpx directly to avoid algosdk client header issues.

Run: /Users/anas/Projects/Algo/agentid/contracts/.venv/bin/python scripts/fund_and_optin.py
"""
from __future__ import annotations
import os, base64, time
from pathlib import Path
from dotenv import load_dotenv
import httpx
from algosdk import transaction as atxn, encoding

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / "agents" / "buyer" / ".env")
load_dotenv(ROOT / "agents" / "seller" / ".env", override=False)

ALGOD_URL = "https://testnet-api.4160.nodely.dev"
HEADERS   = {"User-Agent": "agentid/1.0"}
USDC_ASA  = 10458941
MIN_FEE   = 1_000

BUYER_ADDR  = os.getenv("BUYER_ADDRESS", "")
BUYER_PK    = os.getenv("BUYER_PRIVATE_KEY", "")
SELLER_ADDR = os.getenv("SELLER_ADDRESS", "")
SELLER_PK   = os.getenv("SELLER_PRIVATE_KEY", "")

def get_account(addr):
    r = httpx.get(f"{ALGOD_URL}/v2/accounts/{addr}", headers=HEADERS, timeout=10)
    if r.status_code == 404: return {}
    r.raise_for_status(); return r.json()

def get_params():
    r = httpx.get(f"{ALGOD_URL}/v2/transactions/params", headers=HEADERS, timeout=10)
    r.raise_for_status(); return r.json()

def send_txn(raw_bytes):
    r = httpx.post(f"{ALGOD_URL}/v2/transactions", content=raw_bytes,
        headers={**HEADERS, "Content-Type": "application/x-binary"}, timeout=10)
    if not r.is_success: raise Exception(f"send_txn {r.status_code}: {r.text[:200]}")
    return r.json()["txId"]

def wait_confirmed(txid, timeout=15):
    for _ in range(timeout):
        r = httpx.get(f"{ALGOD_URL}/v2/transactions/pending/{txid}", headers=HEADERS, timeout=10)
        if r.is_success and r.json().get("confirmed-round"):
            print(f"    confirmed round {r.json()['confirmed-round']}"); return
        time.sleep(2)
    print("    not confirmed in time")

def optin(pk_b64, address, asset_id, label):
    p = get_params()
    sp = atxn.SuggestedParams(fee=MIN_FEE, first=p["last-round"], last=p["last-round"]+1000,
        gh=p["genesis-hash"], gen=p["genesis-id"], flat_fee=True)
    txn = atxn.AssetTransferTxn(sender=address, receiver=address, amt=0, index=asset_id, sp=sp)
    signed = txn.sign(pk_b64)
    raw = base64.b64decode(encoding.msgpack_encode(signed))
    txid = send_txn(raw)
    print(f"  {label} opt-in txid: {txid}")
    wait_confirmed(txid)

def dispense(address, label):
    try:
        r = httpx.post("https://bank.testnet.algorand.network/dispense",
            json={"receiver": address, "amount": 10_000_000}, timeout=15)
        print(f"  {'OK' if r.status_code in (200,201) else 'WARN'} dispenser {r.status_code} for {label}")
    except Exception as e:
        print(f"  ERROR dispenser: {e}")

def show(addr, label):
    info = get_account(addr)
    if not info: print(f"  {label}: not found"); return info
    algo = info.get("amount",0)/1e6
    assets = {a["asset-id"]: a["amount"] for a in info.get("assets",[])}
    print(f"  {label}: {algo:.3f} ALGO | USDC: {assets.get(USDC_ASA,'NOT OPTED IN')}")
    return info

def main():
    print(f"\nBuyer:  {BUYER_ADDR}\nSeller: {SELLER_ADDR}\n")
    print("Balances:"); buyer_info = show(BUYER_ADDR,"Buyer"); seller_info = show(SELLER_ADDR,"Seller")

    if buyer_info.get("amount",0) < 2_000_000:
        print("Funding buyer..."); dispense(BUYER_ADDR,"Buyer"); time.sleep(6)
    if not seller_info or seller_info.get("amount",0) < 2_000_000:
        print("Funding seller..."); dispense(SELLER_ADDR,"Seller"); time.sleep(6)

    buyer_info = get_account(BUYER_ADDR); seller_info = get_account(SELLER_ADDR)
    buyer_assets = {a["asset-id"] for a in buyer_info.get("assets",[])}
    seller_assets = {a["asset-id"] for a in seller_info.get("assets",[])}

    if USDC_ASA not in buyer_assets:
        print("Opting buyer into USDC..."); optin(BUYER_PK, BUYER_ADDR, USDC_ASA, "Buyer")
    else: print("Buyer already has USDC opt-in")

    if USDC_ASA not in seller_assets:
        print("Opting seller into USDC..."); optin(SELLER_PK, SELLER_ADDR, USDC_ASA, "Seller")
    else: print("Seller already has USDC opt-in")

    print("\nFinal:"); show(BUYER_ADDR,"Buyer"); show(SELLER_ADDR,"Seller")
    print(f"\nGet testnet USDC: https://usdcfaucet.com/ (Algorand Testnet)\nBuyer: {BUYER_ADDR}")

if __name__ == "__main__":
    main()
