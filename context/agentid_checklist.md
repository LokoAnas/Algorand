# AgentID — Implementation Checklist

> Everything that must exist for the project to be complete.
> Organised by phase: **Hackathon (36h)** → **Milestone 1** → **Milestone 2**
> Items marked 🏆 are directly tied to prize unlock conditions.
> Items marked 💰 are bonus track requirements.

---

## ✅ Phase 0 — Before You Write a Single Line of Code

- [ ] All testnet wallets created and funded
  - [ ] Seller-A wallet
  - [ ] Seller-B wallet
  - [ ] Buyer wallet
  - [ ] Attacker wallet (for bad actor demo)
  - [ ] 3 Genesis cohort wallets
- [ ] All `.env` files filled in across all sub-projects
- [ ] AlgoKit installed and `algokit localnet start` verified working
- [ ] AWS Bedrock access confirmed (Claude Haiku reachable via boto3)
- [ ] Algonode testnet RPC confirmed reachable
- [ ] Folks Finance xALGO testnet contract address confirmed
- [ ] Quantos EURO ASA ID on testnet confirmed
- [ ] Docker installed and `docker-compose` verified working
- [ ] All `requirements.txt` installed in isolated venvs per sub-project
- [ ] `npm install` completed in `ui/`

---

## 🏗️ Phase 1 — Smart Contract (`contracts/`)

### Agent Registration
- [ ] `register_agent` — stores agent DID and metadata in box storage
- [ ] Agent record schema defined (DID, metadata, created_at block)

### Score Storage
- [ ] Per-agent box storage layout defined
- [ ] Raw signal ledger stored per agent (settlement events with timestamp, value, asset, counterparty)
- [ ] Cached score snapshot stored per agent with `last_computed_at` block number
- [ ] Lazy checkpoint logic — return cached score if within 100 blocks, recompute if stale

### Signal 1 — Settlement Finality Rate (25%)
- [ ] `record_settlement` method — records confirmed/failed settlement
- [ ] Finality rate formula: `confirmed / (initiated + 0.001)`
- [ ] Running counters updated atomically on each settlement

### Signal 2 — Counterparty Diversity Index (20%)
- [ ] Unique counterparty addresses tracked per agent
- [ ] Diversity formula: `log(unique + 1) / log(1001) × 100`
- [ ] Self-dealing detection (same address as counterparty rejected)

### Signal 3 — Time-Weighted Decay (20%)
- [ ] Settlement timestamps stored per event
- [ ] Decay formula: `e^(−0.01 × days_since)` applied per event
- [ ] Records older than 365 days pruned on recompute

### Signal 4 — Stake-Weighted Endorsement (20%)
- [ ] `endorse_agent` method — locks ALGO, records endorser + stake
- [ ] Endorsement score formula: `sum(endorser_stake × endorser_score / 100)`
- [ ] Self-endorsement rejected
- [ ] Endorsement only allowed from Verified tier (score 80+)

### Signal 5 — Dispute Ratio (10%)
- [ ] `file_dispute` method — files dispute against a settlement
- [ ] Rule A: disputer must lock 2× transaction value as stake
- [ ] Rule B: dispute impact = `(dispute_value / total_volume) × base_penalty`
- [ ] Stake slashed 50% and sent to disputed agent if dispute ruled invalid
- [ ] Dispute window: 24 hours after settlement

### Score Formula
- [ ] Final score formula assembled from all 5 signals
- [ ] `−15` penalty flags for dispute ratio > 10%
- [ ] `−15` penalty for unresolved dispute older than 72 hours
- [ ] "Caution" flag set on contract when score < 20
- [ ] Score hard-capped at 100

### Staking (Folks Finance xALGO) 💰
- [ ] `stake_on_agent` — deposits ALGO into Folks Finance xALGO pool
- [ ] xALGO balance stored in agent record
- [ ] `slash_stake` — unstakes proportional xALGO on upheld dispute
- [ ] `unstake_from_agent` — builder can withdraw stake minus holds
- [ ] Stake amount and xALGO position visible on `read_score`

### Reputation Sandbox
- [ ] `set_sandbox_certified` method — sets certificate flag per agent
- [ ] `scenarios_passed` counter stored on agent record
- [ ] Certificate visible on `read_score` response

### Genesis Protocol
- [ ] `genesis_initialize` method — sets Genesis Score 50 on founding cohort
- [ ] Genesis score stored as separate field (not mixed with earned score)
- [ ] Genesis expiry block stored (decays via Signal 3 time-decay naturally)
- [ ] Genesis flag visible on `read_score` as "Genesis-Assigned: 50 — expires block #X"

### Quantos EURO Attestation 💰
- [ ] `euro_attestation_flag` field in agent box storage
- [ ] Flag settable by recognised Quantos oracle address only
- [ ] Flag visible on `read_score` response

### Contract Compilation & Deployment
- [ ] Contract compiles cleanly via `algokit compile`
- [ ] `AgentID.arc32.json` generated (for Bazaar + Lora App Lab)
- [ ] `AgentID.arc56.json` generated
- [ ] Contract deployed to Algorand **testnet** 🏆
- [ ] App ID saved to `.env` files across all sub-projects
- [ ] `genesis_initialize` called with 3 founding cohort addresses

---

## 🏗️ Phase 2 — Middleware (`middleware/`)

### x402 Payment Interception
- [ ] FastAPI app running on port 8000
- [ ] x402-avm middleware mounted on payment routes
- [ ] USDC accepted as payment asset
- [ ] EURO (Quantos) accepted as payment asset alongside USDC 💰
- [ ] Facilitator URL pointed at GoPlausible testnet facilitator

### AgentID Score Query
- [ ] Agent score queried from contract box storage in < 50ms
- [ ] Cached reads within 100-block window (no redundant contract calls)
- [ ] Score decoded from ARC-4 struct into typed object

### Access Tier Enforcement (Mechanism 1 — Velvet Rope)
- [ ] Seller declares minimum score floor on their route
- [ ] Buyer score queried before payment is approved
- [ ] `402 Insufficient Trust Score` returned when buyer score < floor
- [ ] Buyer score and tier included in 402 response headers

### Dynamic Fee Compression (Mechanism 2)
- [ ] Score 90+ → 0.05% facilitator fee applied
- [ ] Score 65–89 → 0.10% fee
- [ ] Score 50–64 → 0.15% fee
- [ ] Score < 50 → 0.30% fee
- [ ] Fee tier injected into payment middleware config per request

### Atomic Group Composition
- [ ] USDC payment tx + score_update tx composed as one atomic group
- [ ] EURO payment tx + score_update tx composed as one atomic group
- [ ] Both-or-neither atomicity — if either tx fails, both revert
- [ ] Atomic group hash visible on Lora block explorer after submission

### Response Headers
- [ ] `X-AgentID-Score` header on every response
- [ ] `X-AgentID-Tier` header on every response
- [ ] `X-AgentID-Fee-Rate` header on every response
- [ ] `X-AgentID-Stake` header showing builder stake in microALGO
- [ ] `X-AgentID-EURO-Attested` header (true/false)

### Bazaar Integration Stub
- [ ] `X-AgentID-Score` and `X-AgentID-Tier` added to Bazaar-compatible headers
- [ ] Bazaar discovery extension declared (`discoverable: true`)
- [ ] Resource metadata registered with input/output schema

### Health Endpoint
- [ ] `GET /health` returns network, contract App ID, and current block height
- [ ] Used to verify middleware is live before pitch

---

## 🏗️ Phase 3 — Agents (`agents/`)

### Seller Agent (port 8001)
- [ ] FastAPI app running on port 8001
- [ ] x402 middleware protecting the paid `/data` endpoint
- [ ] Endpoint returns a demo payload (weather data stub)
- [ ] On successful payment: submits score_update tx to contract
- [ ] Score updated atomically with payment (same atomic group)
- [ ] `GET /health` liveness endpoint

### Buyer Agent (loop, no port)
- [ ] Discovers Seller-A and Seller-B addresses (hardcoded for demo)
- [ ] Queries AgentID score for each seller via middleware
- [ ] Enforces minimum score floor (default: 60)
- [ ] AWS Bedrock (Claude Haiku) called to select best seller
- [ ] Sends USDC x402 payment to chosen seller
- [ ] Sends EURO x402 payment to chosen seller
- [ ] Logs every step in clean demo-readable terminal format
- [ ] Loops every 15 seconds during demo

### Attacker Script (one-shot, no port)
- [ ] Creates fresh testnet wallet
- [ ] Funds wallet from Algonode dispenser
- [ ] Submits 5 micro-payment disputes against Seller-A
- [ ] Prints Rule A stake lock cost per dispute
- [ ] Prints Rule B impact calculation per dispute
- [ ] Reads and prints Seller-A score after all disputes (shows unchanged)
- [ ] Runs in under 20 seconds end-to-end

### Seeder Scripts (one-shot, no port)
- [ ] `seed_seller_a` — 50+ real settlements with diverse counterparties
- [ ] `seed_seller_a` — stakes 500 ALGO via xALGO
- [ ] `seed_seller_a` — sets EURO attestation flag
- [ ] `seed_seller_a` — runs 3 Sandbox scenarios and issues certificate
- [ ] `seed_seller_a` — verifies final score is 90+ before exiting
- [ ] `seed_seller_b` — 6 settlements with 2 upheld disputes, score 28–35
- [ ] `seed_buyer` — 20+ clean settlements, score ~65, Sandbox certified
- [ ] `seed_genesis` — calls `genesis_initialize` with 3 founding addresses
- [ ] `run_sandbox_scenarios` — runs all 3 scenarios, issues certificate

---

## 🏗️ Phase 4 — Frontend (`ui/`)

### Reputation Card Page (`/lookup`)
- [ ] Address input field — validates 58-char Algorand format
- [ ] Fetches score from contract box storage via algosdk on submit
- [ ] Animated score number (0–100) with colour shift by tier
- [ ] Tier badge shown (Scout / Reliable / Trusted / Verified / Elite)
- [ ] Fee rate chip next to tier ("Elite · 0.05% fee")
- [ ] 5 signal progress bars with label, weight %, and current value
- [ ] Builder stake display ("500 ALGO → earning X% APY via xALGO")
- [ ] EURO attestation flag (✓ or ✗)
- [ ] Sandbox certificate badge ("✓ 3/3 scenarios · block #XXXXXX")
- [ ] Genesis badge if set ("Genesis Score: 50 — expires block #X")
- [ ] Settlement count, dispute count, USDC/EURO breakdown
- [ ] "View on Lora ↗" explorer link
- [ ] Loading skeleton while fetching
- [ ] Clean error states ("Agent not found", "RPC unavailable")

### Demo Dashboard Page (`/`)
- [ ] Side-by-side score cards for Seller-A and Seller-B
- [ ] "Protocol chose →" arrow pointing to Seller-A automatically
- [ ] Auto-refresh both scores every 30 seconds
- [ ] Genesis panel showing 3 founding cohort agents with expiry blocks
- [ ] Live event feed scrolling settlement events as they land
- [ ] "TestNet" network badge visible in header
- [ ] All 4 visual areas readable simultaneously on one screen

### Redux Store
- [ ] `score` slice: fetch, success, failure, clear actions + reducer + saga
- [ ] `dashboard` slice: fetch both sellers, live polling saga
- [ ] `ui` slice: network toggle, active address, live feed toggle

### General
- [ ] SCSS variables defined for all 5 tier colours
- [ ] Animations: score count-up, progress bar fill, feed slide-in
- [ ] i18n structure in place (English only, ready for German post-hackathon)
- [ ] React Router: `/` → Dashboard, `/lookup` → ReputationCard
- [ ] Vite dev server confirmed running on port 5173

---

## 🏗️ Phase 5 — Demo Readiness (Pre-Pitch)

### On-Chain State Verified
- [ ] Seller-A score is legitimately 90+ on testnet
- [ ] Seller-B score is 28–35 on testnet
- [ ] Buyer score is ~65 on testnet
- [ ] Seller-A has 500 ALGO staked via xALGO — confirmed in Folks Finance pool
- [ ] Seller-A EURO attestation flag is set in contract
- [ ] Seller-A Sandbox certificate shows 3/3 on reputation card
- [ ] Genesis panel shows 3 agents with "Genesis Score: 50 — expires block #X"
- [ ] `scripts/verify_state.py` run and all scores match expected values
- [ ] `scripts/check_xalgo.py` run and xALGO yield is accruing

### Demo Setup
- [ ] All 4 panels arranged on screen simultaneously (no window switching)
- [ ] Panel A — terminal with buyer agent loop running
- [ ] Panel B — dashboard with Seller-A vs Seller-B side by side
- [ ] Panel C — Lora explorer on TestNet showing recent tx groups
- [ ] Panel D — reputation card for Seller-A with all 5 signal bars
- [ ] Attacker script staged and ready to fire on keypress
- [ ] Backup demo video recorded (full loop, max 3 minutes)
- [ ] QR code printed and on the table
- [ ] Algonode fallback RPC configured in `.env`
- [ ] Full demo loop rehearsed 5 times end-to-end

### Pitch Materials
- [ ] Slide 1 — The Problem (three identical-looking Bazaar agents)
- [ ] Slide 2 — The Solution (AgentID, 5 signals, 3 mechanisms, sandbox)
- [ ] Slide 3 — The World It Creates (Proof-of-Excellence economy + ARC)
- [ ] Milestone roadmap slide (what's coming in 30 days)
- [ ] Pitch timed to exactly 3 minutes

---

## 📦 Milestone 1 — Post-Hackathon (Weeks 2–6)

### Complete the Scoring Engine
- [ ] Signal 5 — Rule C: Disputer Credibility Score tracking per agent
- [ ] Signal 6 — Cross-chain attestation bridge (Base + Solana source chains)

### Complete the Incentive Layer
- [ ] Mechanism 4 — Mentor Graph (temporary 90-day multiplier, +20% cap, +10 point ceiling)
- [ ] Mechanism 5 — Tier badge ASA minting (non-transferable, frozen on issuance)

### Reputation Sandbox
- [ ] Scenario 4 — 5 transactions at simulated high network load
- [ ] Scenario 5 — handling a disputed transaction gracefully
- [ ] Full 5-scenario certification path complete

### Deployment 🏆
- [ ] Contract deployed to Algorand **mainnet**
- [ ] Open-sourced under MIT licence
- [ ] ARC-4 ABI published
- [ ] Contract verified on Lora (mainnet)

### Bazaar Integration 🏆
- [ ] Formal Bazaar API integration proposal submitted
- [ ] `X-AgentID-Score` and `X-AgentID-Tier` added to Bazaar agent profile endpoints
- [ ] PR submitted to Bazaar codebase

### Prize Unlock Condition 🏆
- [ ] 500 real mainnet reputation updates publicly verifiable on Algorand explorer

### ARC Process
- [ ] Initial ARC draft published: motivation, specification, reference impl, test vectors, security considerations
- [ ] Community comment period opened
- [ ] Initial responses to community feedback

---

## 📦 Milestone 2 — Post-Hackathon (Months 2–4)

### Integrations
- [ ] Alpha Arcade integration spec submitted (trust score gating for prediction markets)
- [ ] Alpha Arcade score threshold calibration agreed

### SDK Release
- [ ] `agentid-py` published on PyPI
- [ ] `agentid-js` published on npm
- [ ] Primary API: `verify(agentAddress) → { score, tier, flags, stake, attestations }`

### Governance
- [ ] On-chain voting for Elite agents activated
- [ ] First governance vote: score weight rebalancing based on mainnet behaviour
- [ ] Eligible voters: Elite-tier agent wallets only

### Formal ARC Submission
- [ ] Complete ARC document submitted to Algorand community
- [ ] Public comment period opened
- [ ] Formal acceptance process begun

### Ecosystem
- [ ] AgentID Hall of Fame registry live (Elite agents with builder attribution)
- [ ] Public analytics dashboard (score distribution, tier progression, staking volume, EURO vs USDC breakdown)

---

## Summary — Items by Category

| Category | Hackathon | Milestone 1 | Milestone 2 |
|----------|-----------|-------------|-------------|
| Smart contract methods | 9 | +2 signals, +2 mechanisms | — |
| Scoring signals active | 5 | +1 (Signal 6) | — |
| Incentive mechanisms active | 3 | +2 (Mentor Graph, Badges) | — |
| Bonus tracks covered | 2 (Folks Finance, Quantos) | — | +1 (Alpha Arcade) |
| Deployment | Testnet | Mainnet | — |
| Prize unlock | Hackathon prize | 500 mainnet updates | — |
| SDK | — | — | npm + PyPI |
| Governance | — | — | ✅ |
| ARC process | Started (draft intent) | Draft published | Formal submission |

---

*Companion documents: `agentid_final_masterplan.md`, `agentid_file_structure.md`, `agentid_point11_demo_strategy.md`, `agentid_tech_stack.md`, `agentid_dev_resources.md`*
