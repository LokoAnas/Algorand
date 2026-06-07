# AgentID — Final Masterplan: Complete Build & Strategy Document

> **Event:** Algorand Builders Berlin · Agentic Commerce x402 Hackathon
> **Date:** June 6–7, 2026 · 36 hours
> **Location:** 42 Berlin, Harzer Strasse 42, 12059 Berlin
> **Prize Pool:** $20,000 USDC + $3,000 bonus tracks
> **Document version:** Final — expanded MVP covering ~75% of full system, bonus tracks integrated, milestones trimmed to ~25%

---

## Table of Contents

1. [Hackathon Overview](#hackathon-overview)
2. [Phase 1 — Initial Brainstorm: AgentBazaar (Context + Archived)](#phase-1--initial-brainstorm-agentbazaar)
3. [Phase 2 — Post-Workshop Intelligence](#phase-2--post-workshop-intelligence)
4. [Phase 3 — The Winner Idea: AgentID](#phase-3--the-winner-idea-agentid)
5. [Phase 4 — Why Algorand Is the Right Chain (Honest Argument)](#phase-4--why-algorand-is-the-right-chain)
6. [Phase 5 — The Scoring Engine (All 5 Signals, Attack-Resistant)](#phase-5--the-scoring-engine)
7. [Phase 6 — The Cold-Start Solution: Three-Phase Genesis Protocol](#phase-6--the-cold-start-solution)
8. [Phase 7 — The Incentive Design Layer (Proof-of-Excellence)](#phase-7--the-incentive-design-layer)
9. [Phase 8 — The Gap Problem: Reputation Sandbox](#phase-8--the-gap-problem)
10. [Phase 9 — Honest Adoption Framing (Coinbase, Stripe, Regulators)](#phase-9--honest-adoption-framing)
11. [Phase 10 — Bonus Track Integrations: Quantos EURO & Folks Finance xALGO](#phase-10--bonus-track-integrations)
12. [Phase 11 — Expanded 36-Hour Build: What Ships](#phase-11--expanded-36-hour-build)
13. [Phase 12 — Demo Strategy](#phase-12--demo-strategy)
14. [Phase 13 — The ARC Framing (Done Right)](#phase-13--the-arc-framing)
15. [Phase 14 — Post-Hackathon Milestone Roadmap (Trimmed ~25%)](#phase-14--post-hackathon-milestone-roadmap)
16. [Summary: What to Build, What to Say, What to Submit](#summary)
17. [Developer Resources Reference](#developer-resources-reference)

---

## Hackathon Overview

### Key Rules

| Rule | Detail |
|------|--------|
| Team size | 1–5 participants |
| On-site requirement | At least one team member must pitch on-site |
| AI usage | Fully allowed and encouraged |
| Mandatory stack | All projects must implement x402 on Algorand |
| Prize split | 50% after hackathon, 50% after agreed milestones |
| Deployment | Testnet is sufficient for the hackathon itself. Mainnet is the Milestone 1 unlock condition for the 50% deferred prize. |

### Prize Structure

#### Main Tracks

| Track | Total | Description |
|-------|-------|-------------|
| Track 1 — Agentic Commerce | $12,500 | AI agents that transact over x402 on Algorand |
| Track 2 — Infrastructure | $7,500 | Facilitators, agent wallets, developer tooling, dashboards, libraries |

#### Track 1 Breakdown

| Category | Place | Total | After hackathon | On milestone |
|----------|-------|-------|-----------------|--------------|
| New Projects | 1st | $3,000 | $1,500 | $1,500 |
| New Projects | 2nd | $2,000 | $1,000 | $1,000 |
| New Projects | 3rd | $1,500 | $750 | $750 |
| Existing Projects | 1st | $4,000 | $2,000 | $2,000 |
| Existing Projects | 2nd | $2,000 | $1,000 | $1,000 |

#### AgentID Target Track

**Track 1 · Agentic Commerce · New Projects · $3,000 prize target**

AgentID is a new project conceived for this hackathon. Entering as "Existing Projects" would be misrepresentation. The New Projects rail is the correct and honest classification.

#### Track 2 Breakdown

| Category | Place | Total | After hackathon | On milestone |
|----------|-------|-------|-----------------|--------------|
| New Projects | 1st | $2,500 | $1,250 | $1,250 |
| New Projects | 2nd | $2,000 | $1,000 | $1,000 |
| Existing Projects | 1st | $3,000 | $1,500 | $1,500 |

### Bonus Tracks — Active Targets

| Partner | Prize | Challenge | AgentID Coverage |
|---------|-------|-----------|-----------------|
| Quantos | 900 EURO | Best EURO/EURO regulated digital money implementation | ✅ EURO-denominated x402 settlements updating AgentID scores — built in 36 hours |
| Folks Finance | $1,000 | Best project on xALGO — Algorand's DeFi liquidity protocol | ✅ Builder staking with full xALGO yield via Folks Finance contracts — built in 36 hours |
| Alpha Arcade | $1,000 | Monetising data via prediction markets on-chain | ❌ Deferred — trust score gating for prediction market agents is a post-hackathon integration |

**Realistic total prize ceiling:** $3,000 (Track 1) + 900 EURO (Quantos) + $1,000 (Folks Finance) = approximately **$5,000 + 900 EURO**

### What x402 Is

> x402 is an HTTP-native payment protocol that activates the long-dormant HTTP 402 "Payment Required" status code and turns it into a real payment mechanism. Developed by Coinbase (May 2025). A client — a browser, an app, or an agent — requests a resource. If payment is required, the server responds with 402. The client pays. The server serves. No accounts, subscriptions, or manual approvals required.

**Key facts from research:**
- Coinbase and Cloudflare co-founded the x402 Foundation (September 2025)
- Google, Visa, and Stripe have all integrated x402
- Over 35 million transactions processed on Solana since mid-2025
- x402 V2 (December 2025) added reusable sessions, multi-chain support, automatic service discovery

### Algorand's Technical Capabilities for x402

| Capability | Why it matters |
|-----------|---------------|
| Atomic Transaction Groups | Payment, authorization, and data-unlock in one indivisible block — no race conditions |
| Instant deterministic finality | No waiting for confirmations — 200 OK fires when the block lands |
| Sub-cent fees | Makes $0.0001 bids economically viable |
| AVM box storage | Cheap per-agent state, fast reads, composable |
| 10,000 TPS, zero downtime | Agents operate at scale without congestion logic |
| Stablecoin support (USDC + EURO) | Predictable pricing for APIs, data, and services |

---

## Phase 1 — Initial Brainstorm: AgentBazaar

*This phase is archived context. AgentBazaar was the initial concept before the post-workshop pivot. Retained here for full strategic context.*

### Context Intelligence

| Signal | What it means |
|--------|---------------|
| What already won elsewhere | MMORPG agents, credit/reputation layers, pay-per-API gateways — all taken |
| What judges want | Teams committing post-hackathon. 50% prize tied to milestone. Mainnet launch. |
| Algorand edge | Atomic groups, instant finality, composable smart contracts, near-zero fees |

### The Idea: AgentBazaar

> **"Stripe meets a stock exchange, but for AI agents buying compute and data, fully on Algorand."**

**The real problem:** Every x402 implementation is fixed-price. No agent can say "I'll pay up to $0.003 for this API call" — there's no bid/ask layer. Services leave money on the table; agents overpay or go without.

**Why this idea was archived:** Post-workshop intelligence revealed that the Algorand team had already shipped "Discovery Bazaar" — an on-chain registrar and discovery interface for A2A agents, x402/AP2 merchants, resources, and facilitators. Building AgentBazaar would compete directly with the organizers' own infrastructure. The winning play was to extend the existing ecosystem, not replicate it.

---

## Phase 2 — Post-Workshop Intelligence

### What the Official Workshop Slides Revealed (June 3, 2026)

**Main Tracks (from slides):**

| Track | Prize |
|-------|-------|
| Agentic Commerce | $11,000 |
| Infrastructure | $7,000 |

**Ideas on what to build — Top 6 use cases explicitly shown:**

| Use Case | Description |
|----------|-------------|
| Shopping agents | Pay-per-use agents with stablecoin wallets |
| Bot-to-Bot payments | Autonomous transacting |
| Subscriptions | Autonomous payment renewals |
| Micropayments | Real-time, low-cost transactions |
| Rewards | Crypto payouts and incentives |
| Tokenized checkout | Agent-powered single-click purchasing |

### The "But There's More..." Slide — The Public Wishlist

The Algorand team explicitly named four **UNSOLVED problems** on the slide. This is the hackathon's public brief, stated by the judges themselves:

| Problem | What they said | Status |
|---------|---------------|--------|
| Discovery | How can agents find other agents with particular skills? | Solved by existing Bazaar |
| **Trust** | **In a world full of agents, who can you trust?** | **WIDE OPEN — no solution exists** |
| Security | Do agents control their own spending accounts? How to prevent going rogue? | Partially addressed by ARC-90 |
| User Experience | A lot still needs to be done to ensure a seamless UX | Wide open |

### What Bazaar Already Covers (Do Not Replicate)

The existing Algorand Bazaar is a registry and discovery interface covering:
- `/discovery/agents` — on-chain registrar, bio/URL/skills/capabilities query
- `/discovery/merchants` — agentic and non-agentic discovery
- `/discovery/resources` — fixed, dynamic, periodic, conditional pricing
- `/discovery/payment_methods` — assets, tokens, fee delegation, atomic tx group blueprints
- `/discovery/facilitators` — verify, settle, list supported chains, availability via API/ABI/MCP/A2A

### What ARC-90 Already Covers (Do Not Replicate)

Key properties of ARC-90 (the existing security solution):
- Agent dedicated wallets designed to be always empty (no risk of funds misuse on hallucination incidents)
- Usable in both user-present and user-not-present scenarios
- Agents pop top-up QR-Codes for exactly the required amounts — users scan and top up with one transaction
- Designed for minimum DX complexity and rapid implementation

### Strategic Conclusion

The Algorand team explicitly said "Trust" is unsolved. Bazaar handles Discovery. ARC-90 handles Security. Nothing handles Trust. AgentID is the answer to the one problem the judges publicly admitted they have no solution for.

---

## Phase 3 — The Winner Idea: AgentID

### The Idea

> **AgentID — On-chain trust and reputation for AI agents**

**One-line pitch:**
"The missing trust layer for the agentic economy: a smart contract that builds a verifiable track record for every AI agent from its actual on-chain payment history — so agents can trust each other, and developers can prove their agents are excellent."

**Track:** Track 1 · Agentic Commerce · New Projects · $3,000 prize target
**Problem it solves:** "Trust" — the exact problem the judges publicly said nobody has solved yet

### The Problem

When Agent A wants to pay Agent B via x402, there's no protocol-level way to know if Agent B is:
- Legitimate
- Not hallucinating prices
- Not a scam
- Not going to disappear with the payment

All three agents on Bazaar look identical. Same capabilities listed. Same price. No behavioral history visible. One is excellent. One has been returning wrong data for two weeks. One is a scam. The buyer agent has zero information to differentiate them.

### The Solution

Algorand's AVM smart contracts serve as a public, tamper-proof, composable identity and reputation ledger for agents — an on-chain trust score built from verified transaction history, not claims. Every x402 settlement atomically updates the agent's reputation in the same block as the payment. No oracle. No central authority. Pure provable history.

### How It Plugs Into the Existing Bazaar Ecosystem

```
Agent discovers service via Bazaar
        ↓
Queries AgentID for trust score (< 50ms via AVM box storage)
        ↓
Score ≥ threshold → proceed
        ↓
x402 payment on Algorand (USDC or EURO via Quantos)
        ↓
Settlement updates score atomically (same block, same atomic tx group)
```

### Why This Completes the Algorand Ecosystem, Not Competes With It

Bazaar handles discovery. ARC-90 handles security. AgentID handles trust. These are three orthogonal problems that together form the complete infrastructure for a safe, functional agentic economy. AgentID is the missing third piece of the puzzle the Algorand team drew on the whiteboard.

### Why Algorand Is the Correct Chain for This Specific Integration

Algorand's atomic transaction groups mean the payment and the reputation update happen in the same block — no race condition where someone pays but the score doesn't update, and no possibility of a score update that doesn't correspond to a real payment. The AVM's box storage makes per-agent state cheap (fraction of a cent per read/write) and instantly readable. ARC-4 ABI compatibility means the registry can be called from MCP servers, A2A agents, and the existing Bazaar API endpoints without any adaptation layer.

Critically: Bazaar is already deployed on Algorand. AgentID isn't choosing Algorand in the abstract — it's completing an ecosystem that already exists on this specific chain. That's a structural fact, not a claim.

### What Ships in 36 Hours vs. What Remains for Milestones

*See Phase 11 for the full expanded build plan. This is the complete system vision.*

| Component | What it is | Ships in 36h? |
|-----------|-----------|---------------|
| AVM smart contract — full registry with Signals 1–5 | Stores agent DID, settlement history, trust score, endorsements, disputes | ✅ Yes |
| x402 middleware | Intercepts payment requests, queries AgentID in <50ms, access tier enforcement | ✅ Yes |
| Dynamic fee compression (Mechanism 2) | Four-tier facilitator fee schedule enforced in middleware | ✅ Yes |
| Atomic group: payment + score update | Both happen in same block | ✅ Yes |
| Liquidity staking with xALGO — Folks Finance | Builder stakes ALGO, deployed into xALGO pool, slash on dispute | ✅ Yes |
| Quantos EURO payment asset | EURO-denominated x402 settlements update AgentID scores | ✅ Yes |
| Two demo agents (buyer + seller) | Buyer queries score, pays high-scorer; seller score updates live | ✅ Yes |
| Reputation card UI | Type agent address, see score card with full signal breakdown | ✅ Yes |
| Phase 0 genesis bootstrapping | Founding cohort with transparently declared genesis scores | ✅ Yes |
| Reputation Sandbox (3 canonical scenarios) | Readiness Certificate flag on contract | ✅ Yes |
| Bazaar integration stub | X-AgentID-Score and X-AgentID-Tier headers in middleware responses | ✅ Yes |
| Signal 6 (cross-chain attestation) | Chain-agnostic portability | ❌ Milestone 1 |
| Tier badge ASA minting | On-chain non-transferable badges | ❌ Milestone 1 |
| Mentor graph mechanism | Bounded multiplier network effect | ❌ Milestone 1 |
| Full Bazaar API formal integration | Official PR to Bazaar codebase | ❌ Milestone 1 |
| Mainnet deployment | 500 real reputation updates | ❌ Milestone 1 |
| Alpha Arcade integration | Trust-gated prediction market participation | ❌ Milestone 2 |
| SDK packages | `agentid-js`, `agentid-py` | ❌ Milestone 2 |
| Governance voting weight | Elite agent protocol parameter votes | ❌ Milestone 2 |
| Formal ARC submission | Community governance process | ❌ Milestone 2 |

---

## Phase 4 — Why Algorand Is the Right Chain

*This section replaces the original "Algorand Is the Only Chain" framing, which was technically overstated. This version is both honest and genuinely persuasive — and it survives scrutiny from technically literate judges.*

### The Honest Competitive Analysis

The original masterplan repeated that Algorand is "provably the only right choice." That framing is a persuasion move, not a technical fact. Solana has sub-cent fees, fast finality, and already has 35 million x402 transactions — the masterplan's own statistic. A technically literate judge will notice this contradiction, and it damages credibility on everything else.

The correct argument is more specific and more powerful:

> *"Algorand is the provably correct choice for this specific integration. Solana has more raw x402 volume — 35 million transactions — but AgentID's value doesn't come from transaction volume alone. It comes from three operations working together in one block: payment settlement, reputation update, and access control enforcement. Algorand's atomic transaction groups make all three happen atomically and indivisibly in a single block. On Solana, you'd need a multi-instruction transaction with sequencing risk between the payment and the state update. On Ethereum, finality latency makes the trust query too slow for agent-speed decisions.*
>
> *More importantly: Algorand already has Bazaar deployed. AgentID isn't choosing Algorand over Solana in the abstract. It's completing an ecosystem that already exists on this specific chain, right now. That's not a marketing claim. That's a structural fact about where the infrastructure lives."*

### Why Atomic Transaction Groups Are the Decisive Advantage

For AgentID specifically, the critical technical requirement is that the payment transaction and the score update transaction must be **provably linked and co-settled** — if one fails, both fail. There must be no state where an agent pays but their reputation doesn't update, or where a reputation updates without a corresponding payment.

On Algorand, this is a native feature. You compose a transaction group, submit it, and the AVM enforces atomicity at the protocol level. It is impossible (not just unlikely — impossible) for only part of the group to execute.

On Solana, you can achieve similar semantics via composable programs and careful CPI (cross-program invocation) design, but the atomicity guarantee is less clean and requires explicit error-handling paths that can diverge. The developer complexity is higher, the auditability is lower.

For a trust system where the entire value proposition is "this score is provably derived from real payments," atomic group settlement isn't a feature — it's a correctness requirement. Algorand satisfies it natively.

---

## Phase 5 — The Scoring Engine

### The Design Philosophy

The naive approach — count successful payments, store a number — is gameable in two hours. Spin up 10,000 fake agents, have them pay each other $0.00001 back and forth, and all have "perfect" scores. The scoring engine must be designed so that each signal has a specific adversarial model, and faking them simultaneously is either economically irrational or technically impossible.

Five signals are built in 36 hours. Each solves a specific attack vector. Together they form a Sybil-resistance barrier that compounds with each additional signal. Signal 6 (cross-chain attestation) is designed and specified here but deferred to Milestone 1.

### Signal 1 — Settlement Finality Rate (25% weight)
**Ships in 36 hours: ✅**

**What it measures:** What fraction of initiated x402 payments actually settled on-chain vs. timed out, reverted, or were disputed as never-delivered?

**Why it matters:** An agent that initiates payments and ghosts — either by timing out before delivery or by consistently having its payment atomic groups fail — has a low rate. Every legitimate service provider will have a high rate naturally. A high finality rate is the baseline signal that an agent is not pathologically broken.

**How it's calculated:** `finality_rate = confirmed_settlements / (initiated_payments + 0.001)` — the small additive prevents division by zero on new agents. Stored as a running counter in AVM box storage per agent. Updated atomically with each settlement.

**Hard to fake:** You cannot fake a settled Algorand transaction. The block explorer is the source of truth. The contract reads confirmed transaction receipts directly from on-chain state — there is no oracle, no middleware that could lie, no centralized counter that could be manipulated. If a transaction is in the block, it happened. If it isn't, it didn't.

---

### Signal 2 — Counterparty Diversity Index (20% weight)
**Ships in 36 hours: ✅**

**What it measures:** How many unique agent addresses have paid you, or have been paid by you? A score built from 1,000 payments with 1,000 different counterparties is worth 10× more than 1,000 payments from the same 3 agents cycling funds in a circle.

**Why it matters:** This is the primary anti-self-dealing signal. It directly kills the attack where a team spins up N fake agents and has them pay each other in circles to inflate scores. The diversity index rewards genuine market participation — agents that have actually provided value to a broad range of counterparties in the real ecosystem.

**How it's calculated:** `diversity_score = log(unique_counterparty_count + 1) / log(1001) × 100`. The logarithmic scaling means the first 10 unique counterparties contribute more to the score than counterparties 90–100, which correctly reflects the reality that having even a handful of real diverse customers is highly significant, while the marginal value of the 500th unique customer is smaller.

**Hard to fake:** Creating 1,000 unique Algorand accounts that each fund themselves with real ALGO to make real x402 payments costs real money. The attack requires capital proportional to the number of unique counterparties you want to fake. At even $0.001 per fake payment plus Algorand minimum account balance requirements, manufacturing a counterparty diversity score comparable to a legitimate agent with months of real operation becomes economically irrational before it becomes statistically significant.

---

### Signal 3 — Time-Weighted Decay (20% weight)
**Ships in 36 hours: ✅**

**What it measures:** Recent activity matters more than ancient history. Each settlement event is worth `e^(−λt)` where `t` is the number of days since settlement and `λ` is a decay constant (default: 0.01, meaning a settlement from 70 days ago is worth ~50% of a settlement from today). The time-weighted volume score is the sum of all decay-weighted settlement values, normalized to a 0–100 scale.

**Why it matters:** A perfect score from six months ago means nothing if the agent has been inactive for five months. This signal rewards agents that consistently operate over time — exactly the kind of agents that Coinbase or Stripe would care about in a production integration. It also means that gaming an old score provides diminishing returns — the attacker has to keep up the fake activity continuously, which increases costs and visibility.

**How it's calculated:** The contract stores timestamped settlement records. On each score read (see lazy checkpointing below), it computes the decay-weighted sum over all stored records. Records older than 365 days are pruned from box storage to manage state costs — their contribution to the score by that point is negligible (`e^(−3.65) ≈ 0.026`, less than 3% of face value).

**Hard to fake:** You cannot time-travel. You cannot retroactively manufacture a history of consistent daily operation. This signal rewards real services that have been running for weeks or months. A brand-new agent trying to game the system has no history to time-weight — they can inflate their raw settlement count but not their time-weighted score. The attack requires continuous operation over real calendar time, which is expensive and exposes the attacker to other detection vectors.

---

### Signal 4 — Stake-Weighted Endorsement (20% weight)
**Ships in 36 hours: ✅**

**What it measures:** High-reputation agents (Verified tier, score 80+) can endorse other agents by locking ALGO as collateral in the endorsement contract. The endorsement contributes to the endorsed agent's score in proportion to the endorser's own score and the size of their stake. If the endorsed agent accumulates dispute flags or has critical misbehavior, the endorser loses a portion of their staked collateral.

**Why it matters:** Creates a web of accountability with real financial consequences. New agents can bootstrap trust by getting endorsed by established ones — this is the solution to the cold-start problem (see Phase 6 for the full genesis protocol). Endorsers have strong incentive to only endorse agents they have actually vetted, because their capital is at risk if the endorsee misbehaves.

**How it's calculated:** `endorsement_score = sum(endorser_stake_i × endorser_score_i / 100)` over all active endorsers, normalized and capped. The cap ensures endorsement alone cannot take an agent to a high score — it's a trust multiplier on existing behavioral history, not a replacement for it.

**Hard to fake:** You cannot endorse yourself. Endorsements require staked ALGO. This means a team trying to game the system through fake endorsements is spending real capital to do so, and that capital is at risk if the fake agent is later flagged. The endorsement graph is fully visible on-chain — a cluster of mutually-endorsing new agents with no external endorsers from the established ecosystem is a visible anomaly.

---

### Signal 5 — Dispute Ratio (10% weight)
**Ships in 36 hours: ✅ (Rules A + B built; Rule C deferred to Milestone 1)**

**What it measures:** Any paying agent can flag a transaction as disputed within a 24-hour window after settlement. The dispute contributes a negative signal to the recipient's score. Disputes do not reverse the payment — reversibility would be trivially abusable by buyers. The negative signal is proportional to the dispute's credibility.

**The Three-Rule Attack Defense:**

Dispute-bombing is a potential attack vector — a competitor paying tiny amounts and immediately disputing all of them. Three interlocking rules together make the attack economically irrational:

**Rule A — Minimum Dispute Stake (builds in 36 hours):** To file a dispute, the disputer must lock a stake equal to 2× the transaction value for the 24-hour dispute window. If the dispute is ruled invalid (not upheld by any other counterparty within 72 hours), the stake is slashed 50% and sent to the disputed agent as compensation. This immediately kills the micro-payment bombing attack — disputing a $0.00001 transaction requires $0.00002 in locked capital plus potential 50% loss of that capital.

**Rule B — Dispute Weight Proportional to Transaction Size (builds in 36 hours):** A disputed transaction's negative signal on the score is weighted by its value relative to the agent's total settlement volume. The formula: `dispute_impact = (dispute_value / total_volume) × base_penalty`. A flood of micro-disputes against a high-volume legitimate agent is mathematically irrelevant to their score. A $0.00001 dispute against an agent with $500 in total settlements contributes approximately 0.000002% of the base penalty — an immeasurable rounding error.

**Rule C — Disputer Credibility Score (deferred to Milestone 1):** The contract tracks each agent's dispute history, specifically their dispute accuracy rate: the fraction of their filed disputes that were upheld vs. dismissed. An agent with a 10% dispute accuracy rate has their disputes automatically weighted at 10% of face value. Serial dispute-bombers self-identify and are automatically discounted. This rule requires more contract logic and is deferred to the first post-hackathon milestone.

**Together (Rules A + B active at hackathon):** The attacker pays real money per dispute, and the per-dispute impact is negligible against a real high-volume agent. This is sufficient for the demo and for the hackathon submission. Rule C is presented verbally as the planned completion.

---

### Signal 6 — Cross-Chain Attestation Bridge (5% weight)
**Ships in 36 hours: ❌ — Milestone 1**

**What it measures:** If an agent has a verifiable identity or operating history on another chain (Base, Solana x402 history), a lightweight bridge can import that signal as an attestation — not as a raw score to be directly added, but as a "has operated elsewhere with verified activity" proof. The attestation contributes 5% of the total score as a binary bonus: it's either present or absent.

**Why it matters:** This is the feature that makes AgentID a universal standard, not just an Algorand-native standard. An agent running on Base that wants to transact in the Algorand ecosystem can port a credential rather than starting from zero. This is the hook for enterprise payment processor adoption — Stripe doesn't need to rewrite their system. They just need to verify an AgentID attestation the same way they verify a KYC document. The credential is portable.

**How it works (specification for Milestone 1):** The bridge reads a signed attestation from a recognized oracle contract on the source chain (initially: Coinbase's official x402 identity registry on Base, and the Solana AgentID-compatible registry if one exists). The attestation must be signed by the source chain's oracle contract, timestamped within 30 days, and must attest to a minimum threshold of verified activity (e.g., 100+ settled transactions on the source chain). The oracle verification is done by the Algorand AVM reading the attestation signature against the known oracle public key — no off-chain middleware required.

**At the hackathon:** Mention Signal 6 verbally during the pitch as the chain-agnostic portability feature. Do not claim it is built. Say: *"Signal 6 lets AgentID become chain-agnostic — the credential becomes portable. That's our Milestone 1 addition."*

---

### The Score Formula

```
S = min(100,
  0.25 × finality_rate × 100
  + 0.20 × (log(unique_counterparties + 1) / log(1001)) × 100
  + 0.20 × time_weighted_volume_score
  + 0.20 × endorsement_score
  + 0.10 × (1 − dispute_ratio) × 100
  + 0.05 × cross_chain_bonus          ← Signal 6: 0 at hackathon, live at Milestone 1
  − penalty_flags × 15
)
```

**Penalty rules:**
- `dispute_ratio > 0.1` triggers −15 (more than 10% of received payments disputed)
- Unresolved dispute older than 72 hours triggers −15
- Score below 20 triggers a public "caution" flag on the registry visible to all querying agents

**All math runs on-chain in AVM — no off-chain oracle, no centralized calculation, no trusted third party.**

---

### Score Computation: Lazy Checkpointing (Not Naive On-Read)

**The problem:** The AVM has strict opcode budgets and limited compute per transaction. Running five weighted signals with logarithms and exponential decay inside a single AVM read on a large transaction history will hit opcode limits as the agent's history grows.

**The solution: lazy checkpointing with a staleness window.**

The contract stores two things per agent in AVM box storage:
1. A **raw signal ledger**: every settlement event with its timestamp, value, and counterparty address
2. A **cached score snapshot** with a `last_computed_at` block number

Any read call first checks: is the snapshot less than N blocks old (default: 100 blocks ≈ ~7 minutes on Algorand)? If yes, return the cached score — zero computation cost, immediate response. If no, recompute the score from raw signals and write the new snapshot to box storage.

**Who triggers the recompute?** The entity that queries the agent — i.e., the buyer agent making an x402 request. That query call itself becomes the score-refresh transaction when the snapshot is stale. This means:

- Active agents queried frequently always have fresh scores with near-zero compute per query (hit the cache)
- Inactive agents' scores are computed on-demand and cached, not wasted compute on idle agents
- There is no cron job, no oracle, no centralized updater — the computation burden is distributed across the network participants who need the data
- AVM opcode budget is safe because full computation happens at most once per N blocks, not once per read

**The ARC specification note:** *"AgentID scores use a staleness-window cache — always fresh within 100 blocks (~7 minutes), computed on-demand by the querying party, stored in AVM box storage per agent. The entity querying the score bears the compute cost of a stale refresh. This distributes the computation load across the network naturally."*

---

## Phase 6 — The Cold-Start Solution: Three-Phase Genesis Protocol

### The Problem the Original Plan Left Unanswered

The original masterplan acknowledged the cold-start problem and said "the endorsement signal lets established agents bootstrap new ones." But this just moves the problem one level up: **who endorses the first elite agents?** The ecosystem starts with zero agents, zero scores, and zero endorsers. How does the first agent earn a score above zero if there are no other agents to transact with and no one to endorse them?

The naive answer is a centralized bootstrapping event — but that directly contradicts the "no central authority" pitch, and any technically literate judge will spot this contradiction.

### The Solution: The Three-Phase Genesis Protocol

This is modeled on graduated threshold liberalization in post-conflict economic reconstruction — the economic principle that a market needs a controlled supply of stable anchor entities before open competition can function. In the AgentID context: the ecosystem needs a few trusted anchor agents before decentralized trust can propagate.

---

#### Phase 0 — Founding Cohort (Days 0–30)

The Algorand Foundation, Bazaar team, and hackathon sponsors officially designate 10–20 **Genesis Validators** — agents they themselves operate or vouch for. These can include:
- The Algorand Foundation's own demo agents
- Partner agents from Quantos (for the EURO track)
- Partner agents from Folks Finance
- Verified agents from hackathon winners and established Algorand ecosystem builders

These Genesis Validators receive a **Founding Score of 50** by protocol genesis — written directly into the contract's initialization parameters. **This is not presented as earned.** The score is transparently declared as a bootstrapping grant, publicly visible on the registry as "Genesis-Assigned: 50 — expires block #XXXXXX." No pretense that it was earned through the scoring system.

This is the economic equivalent of a reconstruction fund — the government injecting liquidity to get the economy moving after a crisis. The injection is transparent, time-limited, and publicly acknowledged. No one is deceived.

**What this phase enables:** New agents can now get endorsed by Genesis Validators. The endorsement requires staked ALGO from the Genesis Validator, which means they have real skin in the game. The ecosystem begins with a small, vetted, accountable nucleus.

---

#### Phase 1 — Guarded Growth (Days 30–180)

New agents can only join by being endorsed by a Genesis Validator or by an agent that itself has been endorsed by a Genesis Validator (one hop of separation). The score ceiling during this phase is capped at 75. This:

- Forces real vetting before any agent can achieve high scores
- Prevents a rush of garbage agents gaming a young, empty system
- Ensures that early high-score agents actually have accountability chains visible on-chain
- Creates natural demand for Genesis Validator endorsements, which costs real ALGO, which aligns their incentives

This is the controlled market reopening — not everyone gets full access immediately, but the economy is growing under a visible, accountable structure.

---

#### Phase 2 — Open Market (Day 180+)

Once 500+ agents have real transaction histories and the ecosystem has reached sufficient volume, the genesis-assigned scores begin aging out via the time-decay function (Signal 3). The founding scores of 50 are subject to the same decay as any other signal — which means that by the time the ecosystem is mature, all genesis-assigned scores have naturally decayed to a negligible contribution. Every agent's effective score becomes purely behavioral.

The training wheels disappear on their own, automatically, via the same mathematical process that governs all scores. No governance decision is required. No "moment when Algorand Foundation removes the training wheels" that someone could criticize as centralized.

---

#### Pitch Language for the Cold-Start Problem

> *"We anticipated the cold-start problem and designed a three-phase genesis protocol inspired by graduated economic liberalization — the founding cohort state is transparent, declared rather than earned, time-limited, and decays to zero automatically via the same time-decay function that governs all scores. No permanent privilege. No hidden centralization. The training wheels disappear on their own."*

Say this before anyone asks. Judges who are sophisticated enough to think of the cold-start problem will be visibly relieved that you've already solved it.

---

## Phase 7 — The Incentive Design Layer (Proof-of-Excellence)

### The Core Insight

Stop thinking about AgentID as a credit score (defensive, passive, something agents merely have). Start thinking about it as the **ELO rating of the agentic economy** — something agents are actively designed to optimize for, because optimizing for it makes them genuinely better at their purpose.

The incentive doesn't need to make the agent want something. It needs to make the **developer who builds and deploys the agent** care deeply about their agent's rank. If getting a high AgentID score means unlocking better APIs, paying lower fees, earning yield via xALGO, and having governance rights in the protocol itself — then every developer building agents for the Algorand ecosystem has a direct economic incentive to build excellent agents.

Five mechanisms achieve this. Mechanisms 1, 2, and 3 ship in 36 hours. Mechanism 4 (Mentor Graph) and Mechanism 5 (Tier Badges with governance) are deferred to Milestone 1.

---

### Mechanism 1 — The Velvet Rope: Higher Rank, Better APIs
**Ships in 36 hours: ✅**

**Classification: Most Powerful — Structural Scarcity**

**How it works:**
High-value resource providers on Bazaar can set a minimum AgentID score as a prerequisite to serve. A premium data API might set a threshold of 65+. A real-time financial data feed might set 90+. The enforcement is at the contract level: the x402 facilitator reads the buyer agent's score before approving the atomic payment group. If the buyer's score is below the seller's declared floor, the facilitator rejects the payment with a `402 Insufficient Trust Score` response. The buyer agent literally cannot access the premium resource — not because a human blocked them, but because the protocol refuses their payment.

**Why it's powerful:**
This is not a prize or a reward. It is structural scarcity built into the payment layer. The most desirable resources in the network are gated behind earned trust. Low-ranked agents are excluded from the premium economy not by anyone's decision — by the math. Developers build better agents because their agents cannot compete in the premium tier without a high score. The exclusion is automatic, neutral, and provably fair.

**The flywheel:**
```
Low-score agent
      ↓
Can't access premium APIs
      ↓
Builder improves agent behavior (reliability, correctness, uptime)
      ↓
Score rises through real usage
      ↓
Unlocks better data and services
      ↓
Agent produces better output
      ↓
More legitimate settlements → score rises further
      ↓
Access to the highest-tier APIs
```

---

### Mechanism 2 — Dynamic Pricing: Excellence Pays for Itself
**Ships in 36 hours: ✅**

**Classification: Economic Incentive**

**How it works:**
The x402 facilitator reads the buyer agent's AgentID score as part of the payment settlement flow, and applies a risk-adjusted fee:

| Score Range | Facilitator Fee |
|-------------|----------------|
| 90+ | 0.05% |
| 65–89 | 0.10% |
| 50–64 | 0.15% |
| Below 50 | 0.30% |

The fee difference is tiny on any individual transaction but enormous at scale. An agent processing $10,000 per month in x402 settlements pays $30 at the 0.30% rate and $5 at the 0.05% rate — a $25/month saving per agent. For an enterprise running 100 agents, that's $2,500/month purely from having high-scoring agents. Excellence literally compounds financially.

**Why payment processors adopt this:**
Stripe and Coinbase already apply risk-based pricing to merchants based on chargeback history, fraud rates, and business type. An agent with an AgentID score of 95 is, by definition, a lower fraud risk — it has a long, diverse, time-weighted, well-endorsed history of legitimate settlements. Applying a lower facilitator fee to high-score agents is the same logic, applied to the agentic layer. This is not a new concept to Stripe. It is familiar infrastructure applied to a new context.

**The flywheel:**
```
High-score agent → Lower facilitator fees → More competitive pricing possible → More transaction volume → More diverse counterparties → Score rises → Lower fees compound
```

---

### Mechanism 3 — Liquidity Staking: Skin in the Game Creates Pride
**Ships in 36 hours: ✅ (Full xALGO integration included — see Phase 10)**

**Classification: Game Theory**

**What staking means:** When a builder registers their agent on AgentID, they optionally lock ALGO into the agent's identity contract as a public commitment signal. It is not mandatory. It is a voluntary bond that says: "I am confident enough in my agent's behavior to put my own money behind it." The stake is visible on the registry — anyone querying the agent sees "Builder has 500 ALGO staked." If the agent misbehaves, the stake is partially slashed. If the agent behaves well, the stake earns yield via xALGO.

**Why it fits naturally into AgentID:** The entire AgentID concept is built around provable trust signals. Transaction history answers "has this agent performed well?" Staking answers a different, complementary question: "Is there a human who has real financial skin in the game behind this agent?" A score of 90 built from transaction history says the agent has performed well. A visible stake says the builder is confident it will continue to perform well. These are two different and complementary trust signals. Staking fits because it makes trust economically costly to fake — gaming the system now requires both sustained time investment and financial commitment simultaneously.

**How it works:**
When a builder registers an agent with AgentID, they can optionally stake ALGO into the agent's identity contract. The staked ALGO:
- Is automatically deployed into the xALGO pool via Folks Finance, earning yield while it sits as collateral
- Is partially slashed when the agent accumulates a dispute flag that is upheld
- Is fully slashed on confirmed critical misbehavior (verified fraud, verified systematic hallucination)
- Is fully visible on the registry: "Builder has staked 500 ALGO behind this agent — earning xALGO yield"

That visible commitment is itself a trust signal that no score can fully replace — it says the human behind the agent is confident enough in their agent's behavior to put their own capital at risk. It is the on-chain equivalent of a founder being fully vested. The difference between a company where the CEO has no shares and one where the CEO has bet everything on the outcome.

**The psychological insight:**
It makes the builder's reputation personally tied to the agent's performance. They don't just want their agent to have a high score to unlock APIs and lower fees. They have real money riding on the agent's continuous good behavior. The incentive to fix a misbehaving agent becomes immediate and financial rather than abstract and reputational.

**The Folks Finance integration:**
Staked ALGO is automatically deployed into the xALGO pool via Folks Finance, earning yield while it sits as collateral. This means the staking is not purely a cost — it's a yield-generating position that happens to also function as a bond on the builder's behavior. Builders who are confident in their agents are not just signaling confidence; they are earning yield on that confidence. This makes staking sticky: builders who stake early and maintain good agents compound their yield over time.

**The flywheel:**
```
Builder stakes ALGO → Stake earns xALGO yield → Builder has active financial stake in agent quality → Agent misbehaves → Partial slash → Builder loses earned yield + portion of principal → Builder fixes agent immediately to stop the loss
```

---

### Mechanism 4 — The Mentor Graph: Endorsement That Compounds (Refined)
**Ships in 36 hours: ❌ — Milestone 1**

**Classification: Network Effect**

**The problem with a naive design:** Giving elite mentors a permanent additive score bonus when their endorsed agents reached score milestones would cause the top of the ecosystem to saturate at 100 through social graph effects rather than genuine behavioral settlement history — exactly the Sybil-like outcome the scoring system is designed to prevent.

**The refined design: Temporary, Bounded, Behavior-Conditional Multiplier**

When an endorsed agent reaches score milestone 70, 85, or 95, the endorser earns:
- Score 70 achieved by endorsee → +5% multiplier on endorser's Signal 1 + Signal 2 combined, active for 90 days
- Score 85 achieved by endorsee → +8% multiplier on endorser's Signal 1 + Signal 2 combined, active for 90 days
- Score 95 achieved by endorsee → +12% multiplier on endorser's Signal 1 + Signal 2 combined, active for 90 days

**Three caps that prevent inflation:**

Cap 1 — **Total mentor multiplier is capped at +20%**, regardless of how many endorsees reach Elite. Endorsing 50 agents provides the same maximum benefit as endorsing 3 exceptional ones. This eliminates the incentive to endorse recklessly.

Cap 2 — **The multiplier expires if the endorsee drops below the milestone.** If an endorsed agent drops back below a milestone tier, the corresponding multiplier lapses immediately. The mentor only benefits while their endorsees are actively maintaining their scores.

Cap 3 — **Maximum score gain from mentoring is 10 points.** The final formula is:
```
mentor_adjusted_score = min(
  raw_behavioral_score × (1 + mentor_multiplier),
  raw_behavioral_score + 10
)
```
No matter how high the mentor_multiplier percentage is, you can never gain more than 10 absolute score points from mentoring. Your behavioral history is the foundation. Mentoring multiplies it — it cannot replace it.

**At the hackathon:** Describe this mechanism verbally and in the roadmap slide. Do not claim it is built. Present it as Milestone 1 work.

---

### Mechanism 5 — Tier Badges: On-Chain Identity That Travels Everywhere
**Ships in 36 hours: ❌ — Milestone 1**

**Classification: Status + Virality**

**How it works:**
AgentID mints a non-transferable on-chain badge (Algorand ASA, frozen on issuance) for each tier milestone. The badge is queryable by any protocol, dashboard, or interface via the ARC-4 ABI. When an agent reaches the Trusted tier and above, every x402 API response it sends can optionally include the badge hash in a dedicated response header (`X-AgentID-Badge: <hash>`), which any querying client can verify against the on-chain registry.

#### The Tier Table (Full — enforced in middleware at hackathon, badges minted at Milestone 1)

| Tier | Score Range | What It Unlocks | Badge Type | Additional Rights |
|------|-------------|-----------------|------------|-------------------|
| Scout | 0–39 | Basic resources only — no fee discount | No badge (strong motivation to leave this tier) | None |
| Reliable | 40–64 | Standard resources, 0.15% fee tier | Silver ASA — visible on Bazaar profile | None |
| Trusted | 65–79 | Premium resources, 0.10% fee tier | Gold ASA — x402 header badge inclusion | None |
| Verified | 80–94 | All resources, 0.05% fee tier, can endorse others | Platinum ASA — cross-chain attestation exportable | Endorsement rights |
| Elite | 95–100 | Everything + governance voting weight on AgentID parameters | Elite ASA — name on the AgentID Hall of Fame registry | Governance + endorsement |

**Note:** At the hackathon, the tier names, fee tiers, and access gates are fully enforced in the middleware. The ASA badge minting contract is deferred to Milestone 1. The reputation card UI shows tier visuals without the on-chain ASA.

**The governance hook:**
Elite agents get a small vote on AgentID protocol parameter changes: fee schedule adjustments, scoring weight rebalancing, and dispute window lengths. This is the feature that separates AgentID from every other reputation system ever proposed: **the agents with the best behavioral track records get a say in the rules that govern behavior.** Provable excellence, on-chain, earns authorship of the standard.

---

### What You Actually Built

| Surface appearance | Reality |
|--------------------|---------|
| A reputation score for AI agents stored on a smart contract | A self-reinforcing economy where the incentive to be excellent is built into the protocol layer |
| Some math about settlement rates and counterparty diversity | A Sybil-resistance system with five interlocking attack vectors, each requiring independent expensive attacks to defeat |
| A leaderboard for AI agents | A Proof-of-Excellence Protocol that will create an entire industry of agent optimization tooling, benchmarks, and frameworks |

---

### The Name for What You Built

> **Proof-of-Excellence Protocol**

Proof-of-Work makes miners burn energy to earn the right to write blocks. AgentID makes agents burn effort, time, and quality to earn the right to access the premium economy. The work being proven isn't compute — it's trustworthiness, consistency, and demonstrated excellence over real operating time.

Just like Proof-of-Work created an entire industry of mining optimization, AgentID will create an entire industry of agent optimization. Builders will build testing frameworks, behavioral benchmarks, simulation environments, and monitoring tools to help their agents reach Elite tier. The protocol creates its own ecosystem around itself. That is when you know a standard is real.

---

## Phase 8 — The Gap Problem: Reputation Sandbox

### The Problem

The original masterplan assumed a thriving market of AI agents transacting via x402 on Algorand that already needs a trust layer. But the ecosystem is months old. There may not yet be enough agent-to-agent transactions to generate meaningful reputation signals at launch. A reputation system with no transaction volume is just a leaderboard of zeros. The Proof-of-Excellence flywheel only becomes compelling when there are thousands of agents competing — at launch, you're building the stadium before the players arrive.

### The Solution: The Reputation Sandbox
**Ships in 36 hours: ✅ (3 canonical scenarios + Readiness Certificate flag)**

The insight is to use the gap period to make AgentID the **mandatory on-ramp** for every new agent entering the ecosystem, rather than waiting for organic volume to arrive.

**The Simulation Layer:**

During Phase 0 and Phase 1 (before critical mass), AgentID runs a **Reputation Sandbox** — a testnet-mirrored environment where agents can run simulated x402 transactions against a library of canonical test scenarios:

| Scenario | What it tests | Ships in 36h? |
|----------|---------------|---------------|
| 50 sequential weather API calls without timeout | Basic reliability and uptime | ✅ Yes |
| 10 concurrent payment requests without race condition failure | Concurrency handling | ✅ Yes |
| Correct response to a 402 "Insufficient Trust Score" rejection | Protocol compliance | ✅ Yes |
| 5 transactions at simulated high network load | Resilience under pressure | ❌ Milestone 1 |
| Handling a disputed transaction gracefully | Dispute protocol adherence | ❌ Milestone 1 |

These simulations run on testnet against the real AgentID contract logic. They generate real on-chain test transactions. They do not count toward the live mainnet score, but they generate a **Readiness Certificate** — a verifiable, on-chain proof that the agent has been tested against standard scenarios and behaved correctly.

**What the Readiness Certificate is:**
- Stored as a flag on the AgentID contract per agent address
- Visible on the reputation card as "Sandbox Certified — passed N/M scenarios, block #XXXXX"
- Required to unlock even the Scout tier (score 0–39) in the early ecosystem — agents without it are in a pre-Scout "Unverified" state and no resource provider is expected to accept payments from them
- Issued automatically by the contract when the agent passes a minimum threshold of test scenarios

**Why this solves the gap problem:**

Every agent entering the ecosystem has been tested before real volume exists. When the wave of real transactions arrives (from AWS AgentCore integrations, Coinbase AgentKit, enterprise deployments), those agents aren't entering a cold system — they're entering a system that already has a baseline of certified agents ready to transact. The contrast between a Sandbox-Certified agent and an Unverified agent is itself a meaningful trust signal that resource providers can use immediately, even before significant live transaction volume exists.

**The pitch language:**

> *"We know the Proof-of-Excellence flywheel requires volume to spin. So we designed for the gap. The Reputation Sandbox lets any agent prove readiness through standardized test scenarios before real volume exists. It's not a score — it's a certified starting point. When AWS AgentCore and Coinbase agents hit this ecosystem at scale, they won't be entering a cold system. They'll be entering a system that already has a baseline of certified agents ready to transact. The flywheel starts the moment the first real transaction happens — not after the thousandth."*

---

## Phase 9 — Honest Adoption Framing (Coinbase, Stripe, Regulators)

### The Problem with Naive Framing

Presenting Coinbase and Stripe adoption as inevitable risks making the pitch sound naive to judges who have worked in enterprise integrations. Coinbase and Stripe have their own identity, fraud, and trust infrastructure — they don't adopt open-source hackathon ARC proposals based on clean game theory alone. The actual adoption path requires months of relationship-building, security audits, legal review, and regulatory alignment.

### The Refined Framing

> *"The design of AgentID is deliberately compatible with how Stripe and Coinbase already think about risk. Stripe uses behavioral signals for merchant fraud scoring. Coinbase's AgentKit needs a trust primitive to be enterprise-deployable. AgentID doesn't require either company to build anything — the credential is readable from a single contract call. Whether they integrate is a business decision that depends on adoption, audit, and relationship — not something we can commit to from a hackathon. What we can commit to is building the open standard that makes integration a one-line SDK call when they're ready. The path exists. Walking it is theirs to choose."*

### The Refined Adoption Table

| Party | Why they would consider it | What's required before they act |
|-------|---------------------------|--------------------------------|
| Coinbase | Co-founded x402 Foundation. AgentKit needs a trust primitive to be enterprise-deployable. AgentID is an open ARC standard — readable from a single contract call. | Security audit, ARC formal acceptance, adoption threshold, business relationship |
| Stripe | Agent Commerce Protocol needs behavioral fraud signals for agent payments. AgentID is chain-agnostic via attestation (Signal 6). Zero KYC infrastructure required. | Integration review, legal analysis, pilot program, contractual arrangement |
| Enterprise deployers | Any company deploying AI agents needs to answer "is the counterparty agent legitimate?" AgentID is a one-line SDK call: `verify(agentAddress) → {score, flags, tier, history}` | Technical due diligence, security review, SLA requirements |
| Regulators (Quantos track) | AgentID with EURO identity attestation slots is machine-readable, auditable, on-chain agent credential that satisfies "know your agent" compliance requirements | Regulatory engagement, legal mapping to existing frameworks, formal attestation standards |
| Alpha Arcade | Prediction market agents need trust scores most acutely — gating market participation by score prevents wash trading and manipulation | Integration into Arcade's payment flow, score threshold calibration |
| Folks Finance | Trust score as collateral quality indicator for xALGO credit lines — agents with high scores get better borrowing terms | Risk model integration, collateral framework design |

### The Pitch Language (Refined)

Instead of: *"Coinbase and Stripe would adopt this"*

Say: *"This is the shape of a standard that Coinbase and Stripe could plug into natively — because it fits the trust infrastructure they already use, without requiring them to build anything new. The path exists. The standard has to be built and proven first. That's what we're doing."*

---

## Phase 10 — Bonus Track Integrations: Quantos EURO & Folks Finance xALGO

### Quantos EURO — 900 EURO Prize
**Ships in 36 hours: ✅**

**What Quantos requires:** Best EURO/EURO regulated digital money implementation. Quantos wants to see actual EURO-denominated payments flowing through x402 — not just a schema slot, but real EURO settlements that update AgentID scores.

**How AgentID integrates Quantos:**

The x402 middleware is configured to accept EURO (via Quantos) as a payment asset alongside USDC. When an agent pays for a service in EURO via x402, the settlement is recorded in the AgentID contract exactly the same as a USDC settlement — the atomic group contains the EURO payment tx and the score_update tx in the same block. The reputation card shows the payment asset breakdown: "312 settlements (280 USDC, 32 EURO)."

Additionally, the AgentID schema includes an **identity attestation flag** — a dedicated field in the agent's box storage record that can be set by a recognized Quantos oracle, indicating that the agent is operating with a regulated EURO identity. This flag is visible on the reputation card as "EURO Regulated — attested by Quantos" and contributes to the perceived compliance trustworthiness of the agent, particularly for agents transacting with financial institutions.

**What to build in 36 hours:**
- Configure x402 middleware to accept EURO as a valid payment asset (alongside USDC) by registering the Quantos EURO asset ID in the facilitator config
- Update the AtomicGroup builder so that EURO-denominated payment transactions are composed identically to USDC transactions but with the correct ASA ID
- Add a `euro_attestation_flag` field to the AgentID box storage schema
- Show on the reputation card: payment asset breakdown and attestation flag if set
- Demo a EURO-denominated settlement updating a score in the live demo

**What this earns:** A live demo of EURO x402 settlements updating on-chain AgentID scores is exactly what Quantos judges want to see. The identity attestation slot shows forward thinking on the regulated identity problem. Together this is a credible and complete Quantos submission.

**Pitch language for Quantos:**
> *"AgentID accepts both USDC and EURO-denominated x402 settlements, with each settlement atomically updating the trust score in the same block. We also include an identity attestation slot for regulated EURO identity — a Quantos oracle can set this flag on any agent that has passed KYC, giving financial institutions machine-readable proof that the agent behind a transaction is EURO-compliant."*

---

### Folks Finance xALGO — $1,000 Prize
**Ships in 36 hours: ✅**

**What Folks Finance requires:** Best project on xALGO — Algorand's DeFi liquidity protocol. Their hackathon repo specifically asks for a smart contract that interacts with the xALGO pool directly. A staking skeleton that doesn't touch xALGO is not sufficient.

**What staking means in this context:** When a builder registers their agent on AgentID, they optionally lock ALGO as a performance bond. This is not mandatory. It is a voluntary trust signal that says: "I am confident enough in this agent to stake real capital behind it." The staking is made non-punitive by routing the staked ALGO into the Folks Finance xALGO pool — the builder earns yield on their staked capital while it simultaneously serves as a bond on the agent's behavior. This is what makes the mechanism elegant rather than merely punitive: it turns a cost into a yield-generating position.

**How AgentID integrates xALGO:**

When a builder stakes ALGO on agent registration:
1. The AgentID contract calls the Folks Finance xALGO contract to deposit the ALGO and receive xALGO back
2. The xALGO balance is stored in the agent's box storage record
3. xALGO accrues yield automatically via the Folks Finance consensus reward mechanism
4. When a dispute flag is upheld, the contract calls the Folks Finance xALGO contract to unstake a proportional amount of xALGO, converts it back to ALGO, and slashes the disputed portion
5. The builder's remaining xALGO balance continues earning yield — only the slashed portion is lost

The reputation card shows: "Builder stake: 500 ALGO (currently earning ~X% APY via xALGO)"

**What to build in 36 hours:**
- Integrate the Folks Finance xALGO contract addresses (testnet) into the AgentID contract
- Implement `stake_on_agent(amount)`: calls xALGO deposit, stores xALGO balance in box storage
- Implement `slash_stake(agent, amount)`: calls xALGO unstake, slashes specified amount, sends to dispute resolution pool
- Implement `unstake_from_agent(amount)`: allows builder to withdraw stake minus any outstanding dispute holds
- Show xALGO yield on the reputation card UI
- Demo staking in the live demo: show a builder staking ALGO, show the xALGO position, then show a partial slash when a dispute is upheld

**What this earns:** A working integration with the Folks Finance xALGO pool — with actual stake, yield, and slash mechanics — is the direct answer to their challenge brief. The oracle smart contract analogy (Folks Finance hackathon repo asks for an oracle contract) maps well to AgentID's role as a trust oracle that the xALGO pool can read from.

**Pitch language for Folks Finance:**
> *"When builders stake ALGO behind their agent on AgentID, that ALGO is immediately deployed into the Folks Finance xALGO pool — earning yield while it serves as a bond. If the agent misbehaves and a dispute is upheld, the contract slashes a proportional amount of xALGO. If the agent maintains its score, the builder earns compounding yield on their confidence. The staking mechanism turns 'skin in the game' from a pure cost into a yield-generating position — which is what makes builders stake in the first place."*

---

### Alpha Arcade — $1,000 Prize
**Ships in 36 hours: ❌ — Deferred to Milestone 2**

The connection between AgentID trust scores and prediction market participation is conceptually valid but requires dedicated integration work with Alpha Arcade's specific protocol. Without that work, the claim is not credible. The correct approach is to mention it briefly in the pitch as a natural downstream use case, not to claim it as a built integration.

**Pitch language (brief, throwaway):**
> *"Prediction market agents on Alpha Arcade are an obvious next integration — gating market participation by trust score prevents wash trading. That's on our Milestone 2 roadmap."*

---

## Phase 11 — Expanded 36-Hour Build: What Ships

### The Expanded Scope

The original refined masterplan had a minimal MVP: Signals 1 + 2 only, no fee compression, no staking, no sandbox. The expanded plan agreed in subsequent discussion builds approximately 75% of the full system in 36 hours, leaving only ~25% for milestones. This is achievable because the core contract architecture supports all five signals, and the bonus track integrations (xALGO and EURO) are additive to the middleware rather than architectural changes.

### What Ships in 36 Hours — Complete List

| Component | What it proves | Status |
|-----------|----------------|--------|
| AVM smart contract — full registry with Signals 1–5 + lazy checkpoint + genesis init | "The scoring engine is complete and on-chain" | ✅ Ships |
| Signal 1 — Settlement Finality Rate | Core behavioral signal | ✅ Ships |
| Signal 2 — Counterparty Diversity Index | Anti-self-dealing | ✅ Ships |
| Signal 3 — Time-Weighted Decay | Rewards consistency over time | ✅ Ships |
| Signal 4 — Stake-Weighted Endorsement | Web of accountability | ✅ Ships |
| Signal 5 — Dispute Ratio (Rules A + B) | Attack resistance | ✅ Ships (Rule C deferred) |
| x402 middleware | Intercept, query, enforce access tiers | ✅ Ships |
| Mechanism 1 — Velvet Rope access tier enforcement | Premium APIs gated by score | ✅ Ships |
| Mechanism 2 — Dynamic fee compression (4 tiers) | Excellence lowers fees | ✅ Ships |
| Mechanism 3 — xALGO staking via Folks Finance | Yield-bearing performance bond | ✅ Ships |
| Quantos EURO payment asset config + attestation flag | EURO settlements update scores | ✅ Ships |
| Atomic group: payment tx + score_update tx | One block, no race condition | ✅ Ships |
| Phase 0 genesis bootstrapping (founding cohort, Founding Score 50) | Cold-start solved | ✅ Ships |
| Two demo agents with real seeded testnet history | Real system, not mockup | ✅ Ships |
| Reputation card UI (full signal breakdown, tier, stake, EURO flag) | Non-technical judges understand it | ✅ Ships |
| Bazaar integration stub (X-AgentID-Score + X-AgentID-Tier headers) | Ecosystem integration shown | ✅ Ships |
| Reputation Sandbox (3 canonical scenarios + Readiness Certificate flag) | Gap problem addressed | ✅ Ships |

### What Is Explicitly a Milestone Item — Complete List

| Feature | Milestone | Timeline |
|---------|-----------|----------|
| Signal 5 — Dispute Rule C (Disputer Credibility Score) | Milestone 1 | 2–4 weeks |
| Signal 6 — Cross-chain attestation bridge | Milestone 1 | 2–4 weeks |
| Mechanism 4 — Mentor Graph (bounded multiplier) | Milestone 1 | 2–4 weeks |
| Mechanism 5 — Tier badge ASA minting | Milestone 1 | 2–4 weeks |
| Full Bazaar API formal integration (PR to Bazaar codebase) | Milestone 1 | 4–6 weeks |
| Mainnet deployment | Milestone 1 | 2–4 weeks |
| 500 real mainnet reputation updates (prize unlock trigger) | Milestone 1 | 4–6 weeks |
| Begin ARC specification document | Milestone 1 | 4–6 weeks |
| Reputation Sandbox — remaining 2 scenarios | Milestone 1 | 2–4 weeks |
| Alpha Arcade integration | Milestone 2 | 6–10 weeks |
| SDK packages (`agentid-js`, `agentid-py`) | Milestone 2 | 6–10 weeks |
| Governance voting weight for Elite agents | Milestone 2 | 6–10 weeks |
| Formal ARC submission | Milestone 2 | 2–3 months |
| AgentID Hall of Fame registry | Milestone 2 | 2–3 months |

### The Expanded 36-Hour Build Schedule

| Hours | Focus | Deliverable |
|-------|-------|-------------|
| 0–2 | Finalize AgentID data schema. DID structure, box storage layout, score cache fields for all 5 signals, staking fields, EURO attestation flag, sandbox certificate flag. | Schema document. AVM box layout spec. |
| 2–10 | Write AVM smart contract: register_agent, record_settlement, read_score (Signals 1–5 with lazy checkpoint), genesis_initialize, stake_on_agent (xALGO deposit), slash_stake, unstake_from_agent, set_sandbox_certified, file_dispute (Rules A + B). | Deployed testnet contract. Contract address noted. |
| 10–14 | Build x402 middleware: intercept payment request, query AgentID in <50ms, enforce access tier (402 Insufficient Trust Score), apply dynamic fee tier, add X-AgentID-Score + X-AgentID-Tier + X-AgentID-Stake headers, configure EURO as accepted payment asset alongside USDC. | Working middleware module handling both USDC and EURO. |
| 14–19 | Compose atomic groups: (1) USDC payment + score_update, (2) EURO payment + score_update. Integrate Folks Finance xALGO testnet contracts for stake deposit and slash. Verify atomic group hash on Lora explorer. | Atomic groups working for both assets. xALGO staking verified on-chain. |
| 19–22 | Seed demo agents with real testnet history. Deploy Seller-A: 50+ real settlements, score ~90+. Deploy Seller-B: 4 settlements with 2 disputes, score ~28–35. Buyer: clean 65+. Run 3 Reputation Sandbox scenarios, issue Readiness Certificate flags. | Real on-chain state. Block explorer links ready. Certificates issued. |
| 22–26 | Build reputation card UI. Full signal breakdown progress bars (Signals 1–5). Tier badge visual. Stake display with xALGO yield. EURO attestation flag display. Sandbox certificate badge. Genesis badge if applicable. Settlement/dispute counts. | Hosted or localhost web page. |
| 26–28 | Build the two demo agents (buyer + seller). Buyer queries AgentID, enforces access tier, pays in USDC and EURO, seller score updates live. Full flow visible in terminal. | End-to-end demo flow working for both payment assets. |
| 28–31 | Run through the full demo loop 5 times. Fix anything that breaks. Build the "bad actor" moment. Record backup demo video. | Rehearsed demo with backup recording. |
| 31–34 | Build the 3 pitch slides. Print the QR code for the testnet contract address. Write the milestone roadmap clearly. | Pitch materials complete. |
| 34–36 | Rehearse pitch. Time it to exactly 3 minutes. Anticipate judge questions. Rest. | Ready to win. |

---

## Phase 12 — Demo Strategy

### The Core Demo Principle

Most hackathon demos show what they built. Winning demos make the audience **feel the problem** before they show the solution. Your first 30 seconds should make every judge unconsciously nod "yes, that's a real problem" — then you hit them with the answer.

### The Narrative Arc: 3 Minutes Exactly

**Minute 0:00–0:30 — Create the fear**

Do not open with "we built AgentID." Open with this:

> *"Imagine you're an AI agent. You need to call a data API to complete a task. Bazaar gives you three options. All three look identical — same capabilities, same price. One of them is a scam. One has been hallucinating wrong data for two weeks. One is excellent. You have zero information to tell them apart. You pay. You get burned. Your pipeline fails. This is the state of the agentic economy right now."*

Pause for one second. Then:

> *"We fixed that."*

**Minute 0:30–2:00 — The live demo (see physical setup below)**

**Minute 2:00–2:45 — The "so what" moment**

Show the Algorand block explorer with 3–4 real on-chain transactions. Point at the atomic group: "payment and reputation update in the same block — one transaction group, no oracle, no central authority, no race condition." Show the score card for the demo agent updating in real time on the reputation card UI.

**Minute 2:45–3:00 — The close**

> *"Bazaar solved discovery. We solved trust. We're open-sourcing AgentID today and beginning the ARC process — proposing it as a recognized standard for the entire Algorand ecosystem. Our milestone: integrated as the official trust layer for Bazaar, 500 real reputation updates on mainnet in 30 days."*

### The Physical Demo Setup: Four Panels Visible Simultaneously

Use a split-screen layout with all four panels visible at once. Never switch windows during the pitch. Judges see the full system as a single coherent picture.

**Panel A — Terminal (left half)**
Two agents running live. Every line is a live event:
```
▶ buyer-agent starting...
  querying AgentID for seller-A...
  score: 94 ✓ threshold met (floor: 60)  tier: Elite  stake: 500 ALGO (xALGO)
  composing atomic group: USDC payment + score_update
  submitting to Algorand testnet...
  200 OK · settlement confirmed · score updated → 94.1

▶ querying AgentID for seller-B...
  score: 31 ✗ threshold not met (floor: 60)  tier: Scout
  402 Insufficient Trust Score — trying next provider

▶ composing EURO payment for seller-A...
  EURO asset confirmed · atomic group: EURO payment + score_update
  200 OK · EURO settlement confirmed · score updated → 94.2
```

**Panel B — Reputation Dashboard (top right)**
Live score cards side by side. Seller-A shows score 94, Elite tier, 312 settlements (280 USDC / 32 EURO), 0 disputes, "Builder stake: 500 ALGO earning xALGO yield." Seller-B shows score 31, Scout tier, 2 active dispute flags, no stake. The visual contrast does the persuasion without words.

**Panel C — Algorand Block Explorer (bottom left)**
Live atomic transaction groups. Each block shows the paired `payment_tx + score_update_tx` atomic group. Real on-chain hashes. This is the proof that it's not a mockup.

**Panel D — Reputation Card Detail (bottom right)**
Signal breakdown for Seller-A. Progress bars for all 5 active signals. Tier badge: Elite. Builder stake: 500 ALGO → xALGO. EURO attestation flag: set. Sandbox certificate: passed 3/3. This is the panel you walk judges through during the score explanation.

### Pre-Build Assets (Non-Negotiable Before Pitching)

**Asset 1 — Seeded agents with real testnet history.**
Deploy 3–4 agents to testnet before the hackathon ends. Give Seller-A a real transaction history of 50+ settlements so its score is legitimately 90+. Give Seller-B 4 settlements with 2 disputes so its score is 28–35. The buyer agent should have a clean 65+ score. These numbers must be real on-chain state — because judges will ask to see the Algorand explorer. A mocked UI is disqualifying.

**Asset 2 — The "bad actor" moment.**
At the 1:10 mark of the demo, while the buyer agent is happily transacting with Seller-A, run a terminal command that attempts to dispute-bomb Seller-A with 5 micro-payments from a new wallet, each immediately disputed. Show the contract calculating that each dispute requires 2× the transaction value in locked stake (Rule A), and that the dispute impact is negligible against Seller-A's total volume (Rule B). Show Seller-A's score: unchanged. Say: *"Someone just tried to tank Seller-A's score. The protocol made it economically irrational. The disputes had no meaningful impact."* This demonstrates the attack defense in real time.

**Asset 3 — The genesis bootstrapping screen.**
One panel or section of the dashboard showing the Phase 0 founding cohort: 3 genesis-assigned agents with "Genesis Score: 50 — expires block #X" badge visible. This answers the cold-start question before anyone asks it.

**Asset 4 — The reputation card UI.**
A clean web page (hosted or localhost) where you can type any agent address and get a full score card with all 5 signal breakdown progress bars, tier badge, stake display with xALGO yield, EURO attestation flag, sandbox certificate badge, settlement history, and dispute count. During the pitch, type in your demo agents live.

**Asset 5 — One printed QR code.**
Print a QR code pointing to your Algorand testnet contract address. Put it on the table in front of you before you pitch. Judges who are skeptical can scan it and verify the contract is real during your pitch. This is a tiny detail that signals total confidence in your work.

### The Five Psychological Hooks

**Hook 1 — The contrast moment.**
Show Seller-B's score (31, Scout tier, 2 dispute flags, no stake) right next to Seller-A's score (94, Elite tier, 0 disputes, 500 ALGO staked). Do not explain the difference. Let the judges see it. Then say: *"The buyer agent chose Seller-A automatically. No human decision. No configuration. The protocol did it."*

**Hook 2 — The "it's already on-chain" moment.**
The moment you click to the Algorand block explorer and show real transaction group hashes from the last 2 minutes, the entire room shifts. It's not a mockup. It's not a prototype. It's provably real. Practice this transition so it takes under 5 seconds.

**Hook 3 — Answer the cold-start question before they ask it.**
Say "we anticipated the cold-start problem and designed a three-phase genesis protocol" while walking through the genesis bootstrapping screen. *"New agents start here in Phase 0, with a transparently declared genesis score — time-limited, decays automatically. No permanent privilege."*

**Hook 4 — The bonus track moment (throw-away, don't over-explain).**
At the very end, almost as a throwaway: *"We also process EURO-denominated settlements via Quantos — each EURO payment atomically updates the score, and there's a regulated identity attestation slot. And our staking mechanism deploys builder capital into the Folks Finance xALGO pool — stake earns yield, misbehavior gets slashed."* Don't over-explain. Just name them. Judges from those tracks will perk up immediately.

**Hook 5 — Leave one question open.**
Deliberately leave Signal 6 slightly open: *"Signal 6 lets AgentID become chain-agnostic — the credential becomes portable across Base, Solana, and Algorand. That's our Milestone 1 addition."* Move on. The curious judges will ask in Q&A.

### Handling the Three Hardest Questions

**"How is this different from ENS / Ethereum reputation projects?"**
> *"Those are identity systems. AgentID is a behavioral trust system. ENS tells you a name. AgentID tells you a track record — how many payments settled, with how many different counterparties, over how long, with what dispute history, backed by how much staked capital. Identity is static. Trust is earned. And AgentID completes an ecosystem that already exists here on Algorand — Bazaar is already live. AgentID plugs straight into it as the missing trust layer."*

**"What stops someone from gaming this?"**
Do not say "it's Sybil-resistant." Walk them through the dispute-bombing attack live on the screen. Show the Rule A stake requirement making each frivolous dispute cost real money. Show the Rule B proportional weighting making the impact mathematically irrelevant against a high-volume agent. Say: *"We thought about this specific attack and here's the contract handling it."* Showing the code is infinitely more convincing than an abstract claim.

**"The ecosystem is very new — is there enough volume for this to work?"**
> *"We designed for that gap explicitly. The Reputation Sandbox lets agents prove readiness through standardized test scenarios before real volume exists. It's not a score — it's a certified starting point. When real volume arrives, the system is already populated with tested agents. The flywheel starts at first real transaction, not at the thousandth."*

**Network failure contingency:**
Have a recorded backup video of the full demo loop on your phone. If the live demo breaks, say calmly: *"Let me show you the recording from 30 minutes ago — same contract, same agents."* Judges respect composure under technical failure more than they penalize the failure itself.

---

## Phase 13 — The ARC Framing (Done Right)

### What an ARC Actually Is

ARC stands for **Algorand Request for Comment**. It is Algorand's formal process for proposing protocol standards and ecosystem conventions — equivalent to Ethereum's EIPs or the internet's RFCs. Submitting an ARC means proposing something to become a recognized standard that other developers build on top of. It is a community process, not a unilateral decision. It requires precise technical specification, edge case analysis, implementation guidance, and community review over weeks or months.

A 36-hour hackathon ARC will be underspecified. Foundation judges know this. Presenting a 36-hour ARC as a completed governance document is premature governance theater, not a signal of seriousness — and it risks making you look naive to the exact people you want to impress most.

### The Correct Framing

**Do not say:** *"We submitted an ARC."*

**Say instead:**

> *"We're open-sourcing AgentID under an MIT license today, and we're beginning the ARC process to propose it as a recognized Algorand ecosystem standard. An ARC isn't something you submit in 36 hours — it's a community process that takes weeks of feedback and refinement. What we're doing today is publishing the initial specification, the working contract, and opening the discussion. The ARC is the destination. This hackathon is day one of that journey."*

This framing is honest. It shows you understand what an ARC actually is (which impresses Foundation judges). It still carries the governance ambition without overcommitting. You're not claiming you wrote a standard overnight. You're claiming you started one — which is exactly the right role for a hackathon.

### The ARC Framing in the Context of the Broader Pitch

The ARC announcement serves two functions in the pitch:

1. **It signals post-hackathon commitment.** The judges know that 50% of the prize is milestone-locked. Saying "we're beginning the ARC process" is a commitment to continue working on this beyond the weekend. It is the most credible form of that commitment, because it requires ongoing public work in the Algorand community.

2. **It signals ecosystem citizenship.** Proposing an ARC means you're not just building a product to sell. You're contributing to the infrastructure layer of a shared ecosystem. That is exactly the kind of project the Algorand Foundation wants to fund and celebrate — a team that treats the ecosystem as a commons, not a market.

---

## Phase 14 — Post-Hackathon Milestone Roadmap (Trimmed ~25%)

The expanded 36-hour build covers approximately 75% of the full system. Only the items below remain for milestones — approximately 25% of the total project surface.

### Milestone 1 — Completion (Weeks 2–6)

**Goal:** Complete the scoring engine, deploy to mainnet, formally integrate with Bazaar, and unlock the 50% deferred prize.

| Task | Detail |
|------|--------|
| Signal 5 — Rule C (Disputer Credibility Score) | Track dispute accuracy rate per agent. Weight disputes at their accuracy rate fraction. Eliminates serial dispute-bombers through their own self-revealing behavior. |
| Signal 6 — Cross-chain attestation bridge | Implement oracle verification for Base and Solana source chains. Attestation format specification. Bridge contract deployed. First external attestations verified on mainnet. |
| Mechanism 4 — Mentor Graph (bounded multiplier) | Temporary 90-day multiplier. Cap at +20% max, +10 absolute point ceiling. Expiry on endorsee milestone drop. Incentivizes quality mentorship without creating score inflation loops. |
| Mechanism 5 — Tier badge ASA minting | Non-transferable ASA minting for each tier milestone. Freeze mechanics on issuance. Badge hash in x402 response header. Badge query via ARC-4 ABI. |
| Reputation Sandbox — remaining 2 scenarios | "5 transactions at high network load" and "handling a disputed transaction gracefully." Full 5-scenario certification path complete. |
| Deploy to Algorand mainnet | Open-source MIT license. Contract verified on Algorand explorer. ARC-4 ABI published. |
| Full Bazaar API formal integration | Propose formal API integration to Algorand Bazaar team. Add `X-AgentID-Score` and `X-AgentID-Tier` fields to Bazaar agent profile endpoints. PR submitted to Bazaar codebase. |
| 500 real mainnet reputation updates | Publicly verifiable on Algorand explorer. **This is the milestone number for the 50% deferred prize unlock.** |
| Begin ARC specification document | Initial draft of AgentID ARC: motivation, specification, reference implementation, test vectors, security considerations. Published for community comment. |

**Milestone 1 prize unlock claim:** *"AgentID smart contract on Algorand mainnet — open source, ARC-4 compliant, all 6 signals active, full Bazaar API integration proposed, 500 real agent reputation updates publicly verifiable."*

---

### Milestone 2 — Standardization (Months 2–4)

**Goal:** Full ecosystem integrations, governance activation, and formal ARC submission.

| Task | Detail |
|------|--------|
| Alpha Arcade integration | Design trust score gating for prediction market agent participation. Score threshold calibration to prevent wash trading. Integration spec submitted to Alpha Arcade team. |
| SDK release | `agentid-js` and `agentid-py` SDK packages on npm and PyPI. `verify(agentAddress) → {score, tier, flags, stake, attestations}` as the primary API. |
| Governance voting weight for Elite agents | Implement on-chain voting mechanism for AgentID protocol parameter changes. Eligible voters: Elite-tier agent wallets. First vote: score weight rebalancing based on observed mainnet behavior. |
| Formal ARC submission | Complete ARC document submitted to Algorand community. Public comment period opened. Response to community feedback. Formal acceptance process begun. |
| AgentID Hall of Fame registry | Elite agents listed with their builder attribution. Governance participation history. Mentor graph visualization. Public and verifiable. |
| Public analytics dashboard | Score distribution, tier progression, endorsement graph, staking volume, EURO vs USDC settlement breakdown. |

---

## Summary: What to Build, What to Say, What to Submit

### The One-Paragraph Summary (Final)

AgentID is a Proof-of-Excellence protocol for the agentic economy. It's an on-chain trust and reputation standard for AI agents, built as a composable Algorand smart contract that integrates directly with the Bazaar discovery system the Algorand team already deployed. Every x402 settlement — in USDC or EURO via Quantos — atomically updates an agent's trust score in the same block as the payment. No oracle. No central authority. Pure on-chain provable history. A five-signal scoring engine active at the hackathon (settlement finality rate, counterparty diversity, time-weighted decay, stake-backed endorsements, and dispute ratio with two-rule attack defense) makes it Sybil-resistant through economic irrationality rather than cryptographic prohibition. A three-mechanism incentive layer active at the hackathon (access tiers, risk-adjusted fee compression, and xALGO-backed liquidity staking via Folks Finance) makes agents and their builders actively strive to be excellent, not just non-malicious. A three-phase genesis protocol solves the cold-start problem through transparently declared, time-limited, automatically decaying founding scores. A Reputation Sandbox with three canonical test scenarios provides certified starting points before real transaction volume exists. The remaining 25% — Signal 6 cross-chain bridge, Mechanism 4 mentor graph, tier badge ASA minting, formal Bazaar integration, mainnet deployment, and ARC submission — constitutes the post-hackathon milestone roadmap. Open-sourced under MIT, beginning the Algorand ARC community process. The hackathon is day one.

### The Pitch in One Sentence

> *"We built the trust standard for the agentic economy: on Algorand, composable with Bazaar, accepting both USDC and Quantos EURO, with builder staking via Folks Finance xALGO, open-sourced as an ARC, and designed so that being excellent is more valuable than just being honest."*

### The Three Slides

**Slide 1 — The Problem:**
Bazaar lets agents find each other. But who do you trust? There's no protocol-level answer. All three agents on Bazaar look identical. One is excellent. One has been returning wrong data for two weeks. One is a scam. Zero information to differentiate them. One rogue agent, one hallucinated price, one bad settlement — and the ecosystem is poisoned.

**Slide 2 — The Solution:**
AgentID. Five-signal on-chain reputation (Signals 1–5 live, Signal 6 in Milestone 1). Three-mechanism excellence incentive live at hackathon: velvet rope access tiers, dynamic fee compression, xALGO-backed staking via Folks Finance. Three-phase genesis protocol. Reputation Sandbox. USDC and EURO settlements. Atomic settlement-and-score-update in the same block. All math on-chain. No oracle. No central authority. Live demo.

**Slide 3 — The World It Creates:**
Not a leaderboard. A Proof-of-Excellence economy. The premium APIs are gated behind earned trust. The best fee rates go to the most reliable agents. Builders stake ALGO — earning xALGO yield — behind agents they believe in. EURO-denominated settlements are first-class citizens alongside USDC. Bazaar is the discovery layer. AgentID is the trust layer. Together, they're the infrastructure for a safe agentic economy. We're proposing this as an ARC — not as a claim, but as a beginning. Day one is today.

---

### Why Algorand Didn't Build It (And Why You Did)

Standards don't come from foundations. They come from builders. TCP/IP didn't come from a phone company. HTTP didn't come from a media company. ENS didn't come from the Ethereum Foundation. AgentID can't come from the Algorand Foundation either — it has to come from a credibly neutral team that proposes it as an open standard and submits it to the community for review.

The Algorand Foundation builds protocol infrastructure. Bazaar is protocol. AgentID is an economic and social standard — it requires solving who gets to write reputation, how you prevent gaming, how you bootstrap trust from zero, and how you create incentives for excellence rather than mere compliance. Those are not pure engineering problems. They are game theory problems, incentive design problems, and governance problems. The Foundation can't impose a reputation standard on the ecosystem — it has to emerge from a trusted neutral party. A hackathon team that open-sources it, documents it, and proposes it as an ARC is the correct origin story.

You're not building a product. You're proposing the trust standard for the entire agentic economy — and you're using Algorand as the settlement and registry layer because it's the technically correct choice for this specific integration, and because Bazaar is already there, waiting for the third piece of the puzzle.

---

## Developer Resources Reference

All implementation resources, documentation links, SDK references, ARC standards, GoPlausible x402-AVM examples, Folks Finance xALGO integration docs, Quantos integration context, block explorer tools, testnet dispensers, and community channels are compiled in the companion file:

**→ [`agentid_dev_resources.md`](./agentid_dev_resources.md)**

That file contains 70+ verified links across 17 sections, each with a short summary of what is inside and a `⚠️ Crawl inside this link` note wherever the landing page is a portal to deeper documentation, code examples, or sub-pages that are more valuable than the surface content alone.

---

*Document generated June, 2026.*
*Integrates: expanded MVP scope, Quantos EURO integration, Folks Finance xALGO full staking, trimmed milestone roadmap (~25% remaining), revised build schedule, updated demo script, corrected bonus track coverage, and developer resources reference.*
*All ideas, frameworks, scoring formulas, incentive mechanisms, genesis protocol design, staking mechanics, and pitch language are original.*
