# AgentID — Demo Strategy: How to Showcase the Project

> **Aligned with:** `agentid_final_masterplan.md` — Expanded MVP (~75% of full system ships in 36 hours)
> **Last updated:** June 4, 2026
> **What changed from the previous version:** Terminal output updated to include USDC + EURO dual payments, fee tier, and stake display. Panel D updated to show all 5 signals, xALGO yield, EURO attestation flag, and Sandbox certificate. Bad actor moment corrected — Rule C (Disputer Credibility Score) does NOT ship in 36 hours, so the demo now correctly uses Rule A + Rule B only. Bonus track hook updated to describe what is actually built and demoed. New section added: the Quantos EURO moment and the Folks Finance xALGO moment as specific, named demo beats. New section added: hardest Q&A questions with answers.

---

## The Core Demo Principle

Most hackathon demos show *what they built*. Winning demos make the audience *feel the problem* before they show the solution. Your first 30 seconds should make every judge unconsciously nod "yes, that's a real problem" — then you hit them with the answer.

---

## The Narrative Arc: 3 Minutes Exactly

**Minute 0:00–0:30 — Create the fear**

Do not open with "we built AgentID." Open with this:

> *"Imagine you're an AI agent. You need to call a data API to complete a task. Bazaar gives you three options. All three look identical — same capabilities, same price. One of them is a scam. One has been hallucinating wrong data for two weeks. One is excellent. You have zero information to tell them apart. You pay. You get burned. Your pipeline fails. This is the state of the agentic economy right now."*

Pause for one second. Then:

> *"We fixed that."*

---

**Minute 0:30–1:00 — The contrast moment (Hook 1)**

Point at Panel B (Reputation Dashboard). Two score cards side by side. Do not explain them yet. Just let the judges see:

- Seller-A: score 94 · Elite tier · 312 settlements · 0 disputes · Builder stake: 500 ALGO (xALGO) · EURO attested ✓ · Sandbox certified ✓
- Seller-B: score 31 · Scout tier · 2 active dispute flags · no stake

Then say: *"The buyer agent chose Seller-A automatically. No human decision. No configuration. The protocol did it."*

---

**Minute 1:00–1:30 — The live payment flow**

Point at Panel A (Terminal). Walk through the output line by line:

- Buyer queries AgentID for Seller-A → score 94, threshold met
- Buyer queries AgentID for Seller-B → score 31, threshold not met → `402 Insufficient Trust Score`
- Buyer composes atomic group: USDC payment + score_update → 200 OK
- Buyer composes EURO payment for Seller-A → EURO atomic group → 200 OK

Say: *"Two payment assets. Both settle atomically — payment and reputation update in the same block. No oracle. No race condition. If the payment fails, the score doesn't update. If the score update fails, the payment reverts. One group. One block. Both or neither."*

---

**Minute 1:30–2:00 — The bad actor moment**

At exactly 1:10 into the live demo, while the buyer is transacting with Seller-A, run the pre-staged terminal command that dispute-bombs Seller-A:

```
▶ attacker: filing dispute on tx #1 · stake locked: 0.00002 USDC (2× tx value)
▶ attacker: filing dispute on tx #2 · stake locked: 0.00002 USDC
▶ attacker: filing dispute on tx #3 · stake locked: 0.00002 USDC
▶ Rule A: each dispute costs 2× tx value in locked stake
▶ Rule B: dispute impact = 0.000003% of Seller-A total volume
▶ Seller-A score: 94.2 → 94.2 (unchanged — disputes negligible)
```

Say: *"Someone just tried to tank Seller-A's score with five micro-payment disputes. Rule A made it cost real money. Rule B made the impact mathematically negligible against Seller-A's volume. The protocol didn't need to do anything special — the math handled it."*

**Important:** Do NOT say "the Dispute Credibility Score is dropping" during this moment. Dispute Rule C (the Disputer Credibility Score) does not ship in 36 hours — only Rules A and B do. If a judge specifically asks about serial dispute-bombers, the correct answer is: *"Rules A and B handle the immediate attack. Rule C — which tracks disputer accuracy over time and automatically discounts serial bombers — is our first post-hackathon addition."*

---

**Minute 2:00–2:30 — The "it's already on-chain" moment (Hook 2)**

Point at Panel C (Algorand Block Explorer). Show 3–4 real on-chain transaction group hashes from the last 2 minutes. Say:

> *"These are real transactions. Real Algorand testnet. Real atomic groups. The payment hash and the reputation update hash are in the same group — same block, same finality. You can scan the QR code on the table right now and verify the contract exists."*

Hold up the printed QR code briefly, then put it back on the table.

---

**Minute 2:30–2:45 — The "so what" moment**

Walk through Panel D briefly (Reputation Card Detail for Seller-A):
- All 5 signals with progress bars
- Tier: Elite
- Builder stake: 500 ALGO → xALGO, earning yield
- EURO attestation flag: set (Quantos-compatible)
- Sandbox certificate: passed 3/3 scenarios

Say: *"This is not a leaderboard. This is a Proof-of-Excellence economy. The best APIs are gated behind earned trust. Fee tiers reward reliable agents. Builders stake ALGO — earning xALGO yield via Folks Finance — behind agents they believe in. Excellence is more valuable than just being honest."*

---

**Minute 2:45–3:00 — The close**

> *"Bazaar solved discovery. We solved trust. We're open-sourcing AgentID today and beginning the ARC process — proposing it as a recognized standard for the entire Algorand ecosystem. Our milestone: integrated as the official trust layer for Bazaar, 500 real reputation updates on mainnet in 30 days."*

---

## The Physical Demo Setup: Four Panels Visible Simultaneously

Use a split-screen layout with all four panels visible at once. **Never switch windows during the pitch.** Judges see the full system as a single coherent picture. Practice the layout before the hackathon — it should feel effortless.

---

### Panel A — Terminal (left half)

Two agents running live. Every line is a live event. The terminal output below is exactly what should appear — prepare the agents to print in this format:

```
▶ buyer-agent starting...
  querying AgentID for seller-A...
  score: 94 ✓ threshold met (floor: 60)
  tier: Elite  fee-tier: 0.05%  stake: 500 ALGO (xALGO)
  composing atomic group: USDC payment + score_update
  submitting to Algorand testnet...
  200 OK · settlement confirmed · score updated → 94.1

▶ querying AgentID for seller-B...
  score: 31 ✗ threshold not met (floor: 60)  tier: Scout
  402 Insufficient Trust Score — skipping, trying next provider

▶ composing EURO payment for seller-A...
  EURO asset confirmed (Quantos) · atomic group: EURO payment + score_update
  200 OK · EURO settlement confirmed · score updated → 94.2

— bad actor moment (pre-staged, runs at 1:10) —

▶ attacker-wallet: filing dispute on tx #b7a3... · stake locked: 0.00002 USDC
▶ attacker-wallet: filing dispute on tx #c91f... · stake locked: 0.00002 USDC
▶ Rule A enforced: each dispute requires 2× tx value in locked stake
▶ Rule B enforced: dispute_impact = (0.00001 / 500.00) × base_penalty = 0.000003%
▶ seller-A score after 2 disputes: 94.2 (no meaningful change)
▶ protocol: disputes processed, impact negligible
```

---

### Panel B — Reputation Dashboard (top right)

Live score cards side by side. The visual contrast between the two cards does the persuasion without words — do not narrate it, just let judges see it:

| | Seller-A | Seller-B |
|---|---|---|
| Score | 94 | 31 |
| Tier | 🏆 Elite | 🔵 Scout |
| Settlements | 312 (280 USDC / 32 EURO) | 6 |
| Disputes | 0 | 2 active flags |
| Builder stake | 500 ALGO → xALGO yield | None |
| Fee tier | 0.05% | 0.30% |
| EURO attested | ✓ | ✗ |
| Sandbox cert | ✓ 3/3 | ✗ |

---

### Panel C — Algorand Block Explorer: Lora (bottom left)

Live atomic transaction groups on Algorand TestNet. Each block shows the paired `payment_tx + score_update_tx` atomic group with a real group hash. This is the proof that it's not a mockup.

Use Lora: https://lora.algokit.io — set to TestNet. Have your contract's App ID ready to paste into App Lab if a judge asks to query the contract directly.

---

### Panel D — Reputation Card Detail (bottom right)

Full signal breakdown for Seller-A. This is the panel you walk judges through when explaining the score. Show all 5 active signals with labeled progress bars:

| Signal | Weight | Seller-A value |
|--------|--------|----------------|
| Signal 1 — Settlement Finality Rate | 25% | 99% → progress bar: full |
| Signal 2 — Counterparty Diversity | 20% | 87 unique counterparties |
| Signal 3 — Time-Weighted Decay | 20% | High — consistent recent activity |
| Signal 4 — Stake-Weighted Endorsement | 20% | 2 active endorsers |
| Signal 5 — Dispute Ratio | 10% | 0% disputes → clean |

Below the signal bars, show:
- **Tier:** Elite (95–100 range)
- **Builder stake:** 500 ALGO → deposited in Folks Finance xALGO pool, earning ~X% APY
- **EURO attestation:** ✓ Quantos-compatible (flag set in contract)
- **Sandbox certificate:** ✓ Passed 3/3 scenarios · block #XXXXXX
- **Genesis flag:** None — this score is entirely earned behavioral history

---

## Pre-Build Assets: Non-Negotiable Checklist

Every one of these must exist before you walk on stage. If any is missing, the demo feels fake.

### Asset 1 — Seeded agents with real testnet history

Deploy before the hackathon ends:
- **Seller-A:** 50+ real on-chain settlements, score legitimately 90+, Builder stake of 500 ALGO deposited into xALGO, EURO attestation flag set, Sandbox certificate issued for 3/3 scenarios
- **Seller-B:** 6 settlements with 2 disputes, score 28–35, no stake, no cert
- **Buyer:** clean score of 65+, Sandbox certified

These numbers must be real on-chain state — judges will ask to see the Algorand explorer. A mocked UI is disqualifying.

### Asset 2 — The bad actor terminal script

Pre-stage a terminal script (separate window, ready to run on keypress) that:
1. Creates a new wallet with testnet ALGO from the dispenser
2. Submits 5 micro-payment disputes against Seller-A
3. Prints the Rule A stake lock and Rule B impact calculation per dispute
4. Shows Seller-A's score unchanged at the end

Practice running it so it takes under 20 seconds from keypress to final output.

### Asset 3 — Genesis bootstrapping screen

One panel or section of the dashboard showing Phase 0 founding cohort:
- 3 genesis-assigned agents
- Each showing "Genesis Score: 50 — expires block #XXXXXX"
- Timestamp showing when the decay will make the genesis contribution negligible

This answers the cold-start question before anyone asks it.

### Asset 4 — The reputation card UI (React frontend)

A hosted or localhost React page where you type any agent address and get:
- Score (0–100) with animated number
- Tier name and tier badge icon
- All 5 signal progress bars with labels and percentages
- Builder stake display (ALGO amount → xALGO yield rate)
- EURO attestation flag (green checkmark or grey dash)
- Sandbox certificate badge with scenario count and block number
- Genesis badge if applicable
- Settlement count, dispute count, last activity timestamp

During the pitch, type in your demo agent addresses live. The visual is significantly more convincing to non-technical judges than a terminal printout.

### Asset 5 — One printed QR code

Print a QR code pointing to your Algorand TestNet contract address (App ID URL on Lora). Put it on the table in front of you before you pitch. Judges who are sceptical can scan it and verify the contract is real during your pitch. This is a small detail that signals total confidence.

### Asset 6 — Backup demo video (new — not in original plan)

Record a full walkthrough of the demo loop at least 2 hours before the pitch. Store it on your phone in a gallery folder, not in a cloud service that requires login. Play it if the live demo breaks. Never apologize excessively for a technical failure — judges respect composure far more than they penalize the failure.

---

## The Five Psychological Hooks

### Hook 1 — The contrast moment

Show Seller-B's score (31, Scout tier, 2 dispute flags, no stake, no cert) right next to Seller-A's score (94, Elite tier, 0 disputes, 500 ALGO staked, EURO attested, Sandbox certified). Do not explain the difference. Let the judges see it. Then say:

> *"The buyer agent chose Seller-A automatically. No human decision. No configuration. The protocol did it."*

The contrast does the persuasion — you don't have to.

### Hook 2 — The "it's already on-chain" moment

The moment you click to Lora and show real transaction group hashes from the last 2 minutes, the entire room shifts. It's not a mockup. It's not a prototype. It's provably real. Practice this transition so it takes under 5 seconds and feels effortless.

### Hook 3 — Answer the cold-start question before they ask it

Walk through the genesis bootstrapping screen while saying:

> *"We anticipated the cold-start problem and designed a three-phase genesis protocol — founding cohort scores are transparent, declared rather than earned, time-limited, and decay automatically via the same time-decay function that governs all scores. No permanent privilege. The training wheels disappear on their own."*

Say this before anyone raises their hand. Judges who are sophisticated enough to think of the cold-start problem will be visibly relieved you already solved it.

### Hook 4 — The bonus track moment (specific and earned, not a throwaway)

At the 2:30 mark, while pointing at Panel D, say:

> *"Two things worth noting for the bonus track judges. First: every EURO settlement here — all 32 of them — flows through Quantos as the payment asset. EURO settlements update the score atomically, identical to USDC. There's also an identity attestation flag in the contract schema for Quantos-verified agents."*
>
> *"Second: that 500 ALGO builder stake isn't sitting idle. It's deployed into the Folks Finance xALGO pool — earning yield while it serves as a performance bond. The builder is literally earning money on their confidence in their agent."*

Do not over-explain either. Name them once, clearly and specifically. Judges from those tracks will perk up. Move on immediately.

### Hook 5 — Leave one question open

Deliberately leave Signal 6 slightly open. At the very end of the demo, just before the close, say:

> *"Signal 6 is what makes AgentID chain-agnostic — the credential becomes portable across Base, Solana, and Algorand. That's our Milestone 1 addition."*

Move on immediately. Do not elaborate. The curious judges will ask about it in Q&A, giving you another 2 minutes of free stage time.

---

## The Three Hardest Q&A Questions

### "How is this different from ENS or Ethereum reputation projects?"

> *"Those are identity systems. AgentID is a behavioral trust system. ENS tells you a name. AgentID tells you a track record — how many payments settled, with how many different counterparties, over how long, with what dispute history, backed by how much staked capital. Identity is static. Trust is earned. And AgentID completes an ecosystem that already exists here on Algorand — Bazaar is already live. AgentID plugs straight into it as the missing trust layer."*

### "What stops someone from gaming this?"

Do not say "it's Sybil-resistant." Walk them through the dispute-bombing attack that just ran on screen:

> *"You just watched someone try to game it. Rule A required them to stake 2× the transaction value per dispute — real money at risk. Rule B made the impact of each micro-dispute negligible against Seller-A's total volume — mathematically irrelevant. We thought about this specific attack and the contract handled it in real time."*

If they push further and ask about longer-term reputation manipulation: *"Signal 2 — counterparty diversity — makes circular self-dealing expensive at the network level. Signal 3 — time-weighted decay — means you can't bank an old score and coast. Each signal has its own attack model. Together they require simultaneous expensive attacks on six independent vectors."*

### "The ecosystem is very new — is there enough volume for this to work?"

> *"We designed for that gap explicitly. The Reputation Sandbox lets agents prove readiness through standardized test scenarios before real volume exists. It's not a score — it's a certified starting point. Seller-A passed 3 out of 3 scenarios before any live transactions. When real volume arrives from AWS AgentCore and Coinbase AgentKit, agents aren't entering a cold system. They're entering a system that already has a baseline of certified agents ready to transact. The flywheel starts at the first real transaction, not after the thousandth."*

---

## What Can Go Wrong and How to Pre-Empt It

### Network issues — Algorand testnet RPC times out

Fix: switch to Algonode backup RPC (`https://testnet-api.algonode.cloud`) before the pitch. Have it pre-configured in `.env` as the primary endpoint. If the explorer is slow, use the backup video (Asset 6). Never apologize excessively.

### A judge asks to see Rule C (Disputer Credibility Score) in action

Rule C does not ship in 36 hours. The correct response is:

> *"Rules A and B handle the immediate economic attack — you saw that just now. Rule C, which builds a per-disputer accuracy score and automatically discounts serial bombers, is our first addition post-hackathon. It's specified in the contract architecture but we made the deliberate choice to ship Rules A and B first because they cover 95% of the attack surface immediately."*

Do not improvise. Do not claim Rule C is built if it isn't.

### A judge asks to see the Mentor Graph or Tier Badge ASA

Neither ships in 36 hours. The correct response is:

> *"Mechanism 4 — the Mentor Graph — and the non-transferable tier badge ASAs are our Milestone 1 additions, two to four weeks out. The tier logic is fully enforced in the middleware right now — Seller-A is in Elite tier and gets the 0.05% fee rate. The on-chain ASA minting for the badge is the next step."*

### A judge asks which AWS model is powering the buyer agent

> *"The buyer agent uses Claude Haiku via AWS Bedrock — it's making the seller selection decision based on the AgentID scores, deciding whether to dispute, and composing the payment rationale. We chose Bedrock because it gives us model flexibility during the sprint without infrastructure overhead."*

---

## The One Thing Most Teams Miss

Most teams demo their product. You should demo the *problem being solved*, and let the product be the resolution. The moment judges feel the problem personally — *"yes, I would not know which agent to trust"* — your solution becomes inevitable rather than impressive.

Build the emotional setup first. The code is the proof, not the pitch.

---

## Demo Readiness Checklist (Run This 1 Hour Before Pitch)

- [ ] Seller-A has 50+ real settlements on testnet, score legitimately 90+
- [ ] Seller-A has 500 ALGO staked via xALGO (Folks Finance testnet)
- [ ] Seller-A EURO attestation flag is set in the contract
- [ ] Seller-A Sandbox certificate shows 3/3 passed
- [ ] Seller-B has 6 settlements with 2 disputes, score 28–35
- [ ] Buyer agent has clean score 65+
- [ ] All 4 panels are arranged on screen — no window switching required
- [ ] Terminal A is running the buyer-seller loop
- [ ] Bad actor script is staged and ready to run on keypress
- [ ] Panel D (reputation card) shows all 5 signal progress bars correctly
- [ ] Lora explorer is open on TestNet and showing recent transactions
- [ ] Genesis bootstrapping screen is visible with 3 genesis agents and expiry blocks
- [ ] Backup demo video is recorded and accessible on phone (no cloud login required)
- [ ] QR code is printed and on the table
- [ ] `.env` has Algonode as backup RPC
- [ ] Full demo loop rehearsed 5 times — smooth and under 2 minutes
- [ ] Pitch timed to exactly 3 minutes
- [ ] Q&A answers for all three hard questions memorized

---

*Companion documents: `agentid_final_masterplan.md`, `agentid_dev_resources.md`, `agentid_tech_stack.md`*
