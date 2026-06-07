<p align="center">
  <img src="assets/basma-logo.png" alt="Algorand Builders Berlin" width="340" />
</p>

# AgentID — The Trust Standard for the Agentic Economy

> On-chain behavioral reputation for AI agents on Algorand.  
> Built at **Algorand Builders Berlin x402 Hackathon** · June 6–7, 2026 · Solo build · 36 hours.

**Track:** Infrastructure · Agentic Commerce  
**Integrations:** x402 protocol · Folks Finance xALGO · Algorand AVM box storage  
**Network:** Algorand Testnet (App ID `764020669`)

---

## The Problem

The agentic economy is here. AI agents discover services, negotiate, and pay autonomously — with no human in the loop. But every agent looks identical on any registry. There is no way to tell the difference between an agent with 500 clean settlements and one that just registered five minutes ago.

Zero information. Zero recourse. Zero trust.

---

## What AgentID Does

AgentID is an on-chain behavioral trust layer. It tracks what agents actually do — not what they claim — and produces a verifiable, manipulation-resistant score.

- **Score gates access.** Premium APIs require a minimum AgentID score. Low-score agents receive HTTP `402 Insufficient Trust Score` and are blocked by the protocol itself — not by a human.
- **Score compresses fees.** Elite agents (90+) pay 0.05% facilitator fee. Scout agents (<40) pay 0.30%. Excellence compounds financially at scale.
- **Stake backs the score.** Builders optionally stake ALGO into Folks Finance xALGO, earning yield while it serves as a slashable performance bond.
- **Payment and score update atomically.** Every x402 settlement and its corresponding score update land in the same Algorand block — both or neither. No oracle. No race condition.

---

## The Five Scoring Signals

```
Score = min(100,
  0.25 × Signal 1 — Settlement Finality Rate
  0.20 × Signal 2 — Counterparty Diversity
  0.20 × Signal 3 — Time-Weighted Activity Decay
  0.20 × Signal 4 — Stake-Weighted Endorsement
  0.10 × Signal 5 — Dispute Ratio
  + genesis_bonus  (decays to 0 over 30 days)
  + 5              (Sandbox Certificate bonus)
  − 15 × penalty_flags
)
```

All computation runs on-chain in the Algorand Virtual Machine (AVM). No off-chain indexer. No trusted third party.

---

## Score Tiers

| Tier | Score | Fee Rate | Access |
|------|-------|----------|--------|
| Scout | 0–39 | 0.30% | Basic resources only |
| Reliable | 40–64 | 0.15% | Standard resources |
| Trusted | 65–79 | 0.10% | Premium resources |
| Verified | 80–94 | 0.05% | All resources + endorsement rights |
| Elite | 95–100 | 0.05% | Everything + governance voting |

---

## Architecture

```
Buyer Agent ──────────────→ AgentID Middleware (port 8000) ──→ Algorand Testnet
  (Bedrock/Claude Haiku)             │                              │
  Loop every 15s                     │                        AgentID Contract
  Queries scores                     │                        BoxMap[Address → AgentRecord]
  Pays via x402                      │                        5-signal scoring engine
                                     │                        xALGO stake integration
                         x402 payment intercept
                         Score floor enforcement
                         Atomic group composition
                         Dynamic fee tier application
                                     │
                         Seller Agent (port 8001)
                         Monetized MCP-style endpoint
```

---

## The Five Mechanisms

| # | Mechanism | Ships | Classification |
|---|-----------|-------|----------------|
| 1 | **Velvet Rope** — score gates API access | ✅ Today | Structural scarcity |
| 2 | **Dynamic Pricing** — 0.05%–0.30% fee spread by score | ✅ Today | Economic incentive |
| 3 | **Staking** — xALGO bond, yield-bearing, slashable | ✅ Today | Game theory |
| 4 | **Mentor Graph** — Elite endorsement with bounded multiplier | 🔜 Milestone 1 | Network effect |
| 5 | **Tier Badges** — non-transferable ASAs, Elite governance | 🔜 Milestone 1 | Status + virality |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Smart contract | Algorand Python (ARC-4), AVM box storage |
| Middleware | FastAPI, httpx, algosdk |
| Payment protocol | x402 (HTTP 402 native payments) |
| Staking | Folks Finance xALGO pool |
| Decision engine | AWS Bedrock — Claude Haiku 4.5 (cross-region EU) |
| Frontend | React, Redux-Saga, Vite, SCSS modules |
| Infra | Docker Compose |

---

## Project Structure

```
agentid/
├── contracts/          # Algorand Python ARC-4 smart contract
├── middleware/         # FastAPI x402 middleware + scoring engine
├── agents/
│   ├── buyer/          # AI buyer loop — Bedrock + x402 payments
│   ├── seller/         # Monetized seller endpoint (port 8001)
│   ├── attacker/       # Bad actor demo — dispute bomber
│   └── seeder/         # Pre-seeding scripts for demo state
├── ui/                 # React reputation dashboard (port 5173)
├── scripts/            # Wallet creation, state verification, reset
└── tests/              # Pytest — all 5 signals + middleware + agents
```

---

## Quick Start

```bash
# 1. Install all dependencies
cd agentid && make install

# 2. Create and fund testnet wallets
make wallets

# 3. Fill in .env files (AWS Bedrock credentials required)
# See agentid/.env.example for all variables

# 4. Compile + deploy contract to Algorand Testnet
make compile && make deploy

# 5. Seed demo agents with pre-built reputation history
make seed

# 6. Start all services + UI
make demo    # Terminal 1 — middleware + buyer + seller
make ui      # Terminal 2 — React dashboard → http://localhost:5173
```

Full setup guide: [`agentid/README.md`](agentid/README.md)

---

## Demo Flow

1. **Dashboard loads** — Seller-A score ~90+ (Verified/Elite), Seller-B score ~31 (Scout)
2. **Buyer loop runs** — queries AgentID scores for both sellers every 15 seconds
3. **Seller-B rejected** — `402 Insufficient Trust Score`, score below floor of 60
4. **Bedrock selects Seller-A** — higher score, lower fee tier
5. **Atomic payment** — USDC transfer + `record_settlement` call in one Algorand block
6. **Score updates live** — dashboard reflects new settlement count and score
7. **Attack demo** — run `make attack` to fire dispute bomber against Seller-B, score drops further in real time

---

## Roadmap

| Milestone | Timeline | Deliverables |
|-----------|----------|-------------|
| **Hackathon** | Day 0 | Signals 1–5, x402 middleware, xALGO staking, live agents, reputation UI |
| **Milestone 1** | ~30 days | Mainnet, Signal 6 (cross-chain attestation), Mentor Graph, Tier Badge ASAs, Bazaar API |
| **Milestone 2** | ~3 months | `agentid-py` + `agentid-js` SDKs, Elite governance, formal ARC submission |

---

## Why Algorand

- **Atomic transaction groups** — payment and score update co-settle in one indivisible block
- **3.7s deterministic finality** — no confirmation waiting, `200 OK` fires the moment the block lands
- **Sub-cent fees** — micropayments down to $0.0001 are economically viable
- **AVM box storage** — cheap per-agent on-chain state, composable by any contract

---

*Proof-of-Work proved compute. AgentID proves trustworthiness.*

MIT License · [Anas Alnouri](https://github.com/LokoAnas) · Algorand Builders Berlin 2026
