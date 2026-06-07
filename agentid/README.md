# AgentID — Proof-of-Excellence Protocol

> On-chain trust and reputation for AI agents on Algorand.
> Built for the Algorand Builders Berlin x402 Hackathon (June 6–7, 2026).

**Track:** Track 1 · Agentic Commerce · New Projects  
**Bonus tracks:** Quantos EURO + Folks Finance xALGO  
**Contract:** Algorand Testnet (App ID in `.env` after deployment)

---

## What It Is

AgentID is the missing trust layer for the agentic economy. When AI agents discover services via Bazaar, they have zero information to distinguish a reliable API from a scam. AgentID solves this:

- **5-signal on-chain reputation** built from actual payment history
- **x402 integration** — payment and score update in the same Algorand atomic group (no oracle, no race condition)
- **Velvet rope access** — premium APIs gated behind earned trust scores
- **Dynamic fee compression** — Elite agents pay 0.05% vs Scout agents at 0.30%
- **xALGO staking** — builders stake ALGO via Folks Finance, earning yield while it serves as bond
- **EURO settlements** — Quantos EURO payments update scores atomically, identical to USDC
- **Genesis Protocol** — transparent cold-start with decaying founding scores

---

## Architecture

```
Buyer Agent (port: none) ──→ AgentID Middleware (port: 8000) ──→ Algorand TestNet
                                        │                          │
                              x402 payment intercept         AgentID Contract
                              Score query + enforcement       BoxMap[Account, AgentRecord]
                              Atomic group composition
                                        │
                              Seller Agent (port: 8001)
```

---

## Prerequisites

- Python 3.12+
- Node.js 20+
- Docker + docker-compose
- AlgoKit (installed via pipx)
- AWS credentials with Bedrock access (Claude Haiku)

---

## Quick Start

### 1. Install dependencies

```bash
make install
```

### 2. Create and fund testnet wallets

```bash
make wallets
```

### 3. Fill in credentials

Edit the `.env` files — specifically:
- `agents/buyer/.env`: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- All `.env` files: `EURO_ASA_ID_TESTNET` (from Quantos when available)
- All `.env` files: `XALGO_APP_ID_TESTNET` (from Folks Finance testnet)

### 4. Compile and deploy contract

```bash
make compile
make deploy
```

This writes `CONTRACT_APP_ID` to all `.env` files automatically.

### 5. Seed demo agents

```bash
make seed
```

This runs (in order):
1. `seed_genesis.py` — initialise founding cohort
2. `seed_seller_a.py` — 52 settlements, 500 ALGO staked, EURO attested, Sandbox certified
3. `seed_seller_b.py` — 6 settlements, 2 disputes (score ~31)
4. `seed_buyer.py` — 20 clean settlements (score ~65)
5. `run_sandbox_scenarios.py` — issues Readiness Certificate

### 6. Run the demo

**Terminal 1 — All services:**
```bash
make demo
```

**Terminal 2 — UI:**
```bash
make ui
```

Open **http://localhost:5173** for the dashboard.

### 7. Verify state before pitch

```bash
make verify
make xalgo
```

---

## Demo Commands

```bash
make attack        # Run bad actor dispute bomber (demo moment)
make verify        # Check all agent scores
make xalgo         # Check Seller-A xALGO stake status
```

---

## Project Structure

```
agentid/
├── contracts/          # Algorand Python ARC-4 contract
├── middleware/         # FastAPI x402 middleware (port 8000)
├── agents/
│   ├── buyer/         # Buyer loop (no port) — Bedrock + x402 payments
│   ├── seller/        # Seller FastAPI (port 8001)
│   ├── attacker/      # Bad actor demo script
│   └── seeder/        # Pre-pitch demo seeding
├── ui/                # React frontend (port 5173)
├── scripts/           # Dev utilities
└── tests/             # Pytest suites
```

---

## Signal Formula

```
Score = min(100,
  0.25 × Signal 1 (Settlement Finality Rate)
  + 0.20 × Signal 2 (Counterparty Diversity)
  + 0.20 × Signal 3 (Time-Weighted Activity)
  + 0.20 × Signal 4 (Stake-Weighted Endorsement)
  + 0.10 × Signal 5 (Dispute Ratio)
  + genesis_bonus   (decays to 0 over 30 days)
  + 5               (Sandbox Certificate bonus)
  − 15 × penalty_flags
)
```

All computation runs on-chain in the AVM. No oracle. No central authority.

---

## Placeholders — Fill Before Demo

| Variable | Where | How to get |
|----------|-------|------------|
| `EURO_ASA_ID_TESTNET` | All `.env` files | From Quantos testnet documentation |
| `XALGO_APP_ID_TESTNET` | All `.env` files | From Folks Finance testnet contracts |
| `AWS_ACCESS_KEY_ID` | `agents/buyer/.env` | AWS IAM with Bedrock access |
| `AWS_SECRET_ACCESS_KEY` | `agents/buyer/.env` | AWS IAM with Bedrock access |
| `CONTRACT_APP_ID` | Auto-filled by `make deploy` | Set after deployment |
| All wallet addresses | Auto-filled by `make wallets` | Set after wallet creation |

---

## Running Tests

```bash
make test
```

Tests cover all 5 scoring signals, lazy checkpointing, genesis decay, dispute rules A+B, fee engine, tier enforcement, atomic builder, buyer decision engine, and x402 retry loop.

---

## Milestone Roadmap

| Milestone | Target | What ships |
|-----------|--------|-----------|
| 1 (Weeks 2–6) | Mainnet deployment | Signal 6 (cross-chain), Mentor Graph, Tier Badge ASAs, 500 mainnet updates |
| 2 (Months 2–4) | SDK + Governance | `agentid-py`, `agentid-js`, Elite governance voting, formal ARC submission |

---

*Bazaar solved discovery. We solved trust.*  
*AgentID is open-source under MIT. Beginning the ARC process today.*
