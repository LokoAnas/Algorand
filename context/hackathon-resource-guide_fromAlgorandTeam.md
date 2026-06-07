# Hackathon Resource Guide
## x402 on Algorand

Welcome! This guide collects the most relevant resources for building with x402. Algorand's low fees and fast finality make it ideal for micropayments, pay-per-API, and agentic commerce.

---

## 1. Hackathon rules and guidelines

### 📜 Rules & Requirements

- 👥 **Team size:** 1–5 participants
- 🌍 **Remote participation:** Allowed, but at least one team member must be fully on-site and present the final pitch
- 🤖 **AI usage:** Fully allowed and encouraged — we will provide Algorand AI tooling and templates
- 🧱 **Mandatory stack:** All projects must implement x402 on Algorand and adhere to the topic of "Agentic Commerce" to qualify for prizes
- 🕔 Hacking starts 9.00 am 6th of June and finished at 13.00 pm (midday) 7th June
- 👀 All teams who would like to qualify for prizes should stop coding and submit their project and presentation materials before 13.00 on the 7th of June

### 🧩 Two-Tier System: New & Existing Projects

We're building a diverse ecosystem and supporting builders at all stages:

- **New Projects:** Start fresh during the hackathon (no pre-built code)
- **Existing Projects:** If you have an existing project - integrate x402, add Algorand, or extend your product (Web2 or Web3). Clearly explain in the submission what was built (and over what time period) before the hackathon, what did you add during the hackathon as well as the reason for adding that

We welcome everyone.

---

## 💰 Prize Pool

💵 **$21,000+ USDC**

This year, we've increased the prize pool nearly 4× and introduced a system designed to support builders beyond the hackathon.

### ⚖️ New 50/50 Prize Distribution Model

- 50% awarded after the hackathon
- 50% unlocked after completing mutually agreed milestones
- Milestones will be defined individually (e.g. launching on Algorand mainnet)
- If teams choose not to pursue milestones, unclaimed funds will be reallocated to support other winning teams

---

## 🏆 Hackathon Tracks

### 📂 Project Categories

- **New Projects:** Code must be written during the hackathon (ideation can be done beforehand)
- **Existing Projects:** Pre-existing Web2 or Web3 projects integrating x402 on Algorand

---

### 🧠 Track 1: Agentic Commerce — $11,000

Build applications where AI agents transact over x402 on Algorand.
Examples: agents that pay for services, pay-per-use API, or agent-driven marketplaces.

**New Projects**

- 1st place — $2,500 ($1,250 awarded after the hackathon + $1,250 upon milestone completion)
- 2nd place — $2,000 ($1,000 awarded after the hackathon + $1,000 upon milestone completion)
- 3rd place — $1,500 ($750 awarded after the hackathon + $750 upon milestone completion)

**Existing Projects**

- 1st place — $3,000 ($1,500 awarded after the hackathon + $1,500 upon milestone completion)
- 2nd place — $2,000 ($1,000 awarded after the hackathon + $1,000 upon milestone completion)

---

### 🏗️ Track 2: Infrastructure — $7,000

Build the foundational components of the x402 ecosystem.
Examples: facilitators, agent wallets, developer tooling, dashboards, and libraries.

**New Projects**

- 1st place — $2,500 ($1,250 awarded after the hackathon + $1,250 upon milestone completion)
- 2nd place — $1,500 ($750 awarded after the hackathon + $750 upon milestone completion)

**Existing Projects**

- 1st place — $3,000 ($1,500 awarded after the hackathon + $1,500 awarded upon milestone completion)

---

### 🎯 Bonus Tracks - $3000+

- **Quantoz** - Best EURQ/EURD implementation - 900 EURQ (900 EUR) — 2 prizes of 450 EURQ(EUR) each (https://www.quantoz.com/)
- **Alpha Arcade** — Monetising data via prediction markets and x402 - $1000 — 2 prizes of $500 each
- **Folks Finance** — Best project built on top of Folks Finance xALGO - $1000 — 2 prizes of $500 each (https://github.com/Folks-Finance/algorand-js-sdk)

---

### 📌 Participation Guidelines

Teams must choose one main track (Agentic Commerce or Infrastructure) as their primary submission. In addition, teams may opt into one or more bonus tracks if their project aligns with those themes.

We strongly encourage teams to prioritise the viability, clarity, and quality of implementation of their idea rather than trying to optimise for the maximum number of prizes. A focused, well-executed project will stand out more than a scattered approach targeting multiple tracks.

We hope that this hackathon could serve as a launching ground for your ideas and would like to continue supporting viable projects in the future!

Please note that the Algorand Foundation and partners reserve the final right to reallocate the prize pool throughout the hackathon to best reflect the projects it would like to support in its ecosystem.

👉 Please check full event description and information here: https://luma.com/agentic-commerce-hack

---

## 2. Start Here: Official Documentation

**Algorand**

The Algorand Developer Portal has a dedicated x402 guide covering how the protocol works on Algorand, the payment flow (client → server → facilitator), and how to get started. Read this first to build the right mental model.

- [x402 on Algorand Developer Portal](#)
- [x402 + Agentic Commerce on Algorand (overview)](#)

For the underlying protocol, the x402 spec and docs explain the headers, payment payloads, the facilitator role, and the supported networks.

- [x402: protocol repository](#)
- [x402 docs: networks & token support](#)

**Quantoz**

- [Quantoz api / x402](https://docs.ai.quantozpay.com/hackathon/guide/) https://portal.quantozpay.com/documentation/reference
- [npm package](https://www.npmjs.com/package/@ever_amsterdam/x402-euro-eurd)

**Folks Finance**

- [Video introducing Folks Finance xALGO](https://www.youtube.com/watch?v=5ZiCiHiG0QA)
- [SDK for calling the smart contracts](https://github.com/Folks-Finance/algorand-js-sdk)
- [Example usage of SDK](https://github.com/Folks-Finance/algorand-js-sdk/blob/main/examples/xalgo/stake.ts)
- [Smart contracts for direct interaction](https://github.com/Folks-Finance/algo-liquid-staking-contracts)
- [Docs](https://docs.folks.finance/functionalities/xalgo-liquid-staking)

**Alpha Arcade**

- [Learning hub](https://www.alphaarcade.com/how-it-works)

**Featherless AI**

- [Hackathon setup guide and link to $25 of credits (1 month plan)](https://docs.google.com/document/d/1AaRPLEOkMqKHxdj2YBFVXGkUacZEeWyUwQ5C98Il2XY/edit?usp=sharing)

---

## 3. Template

This repo gives you working x402 payment flows on Algorand that you can fork and extend during the hackathon.

- [x402 starter project template (full working demo)](#)

---

## 4. Demos & Tools

Start from working code instead of a blank page. The Dev Portal demo shows a complete x402 payment flow you can clone, VibeKit sets up an Algorand project with one command, and in the GoPlausible facilitator docs, you'll find everything about the hosted facilitator that verifies and settles your x402 payments on Algorand.

- [x402 demo repo](#)
- [VibeKit: AI the skills and tools to build on Algorand with one command](#)
- [GoPlausible facilitator](#)

### 🌟 x402 on Algorand — Deep Dive Demo (Goldmine Resource)

> **[https://github.com/algorandfoundation/x402-demo](https://github.com/algorandfoundation/x402-demo)**
>
> This repository is an absolute goldmine for understanding how x402 works on Algorand. It contains end-to-end working examples of the full payment flow — from client requests and payment headers to facilitator verification and settlement on-chain. If you want to truly understand the protocol mechanics before building, start here.

---

## 5. SDKs & Packages (x402/avm)

Algorand Virtual Machine (AVM) implementation of the x402 payment protocol using the Exact payment scheme with ASA (Algorand Standard Asset) transfers.

- [@x402/avm npm package](#)
- [TypeScript SDK packages & examples](#)

---

## 6. AI Agent Skills

Building with Claude or another coding agent? The Algorand DevRel agent skills give your AI assistant deep knowledge of Algorand smart contracts, x402 (TypeScript and Python), frontends, and project setup, so it writes correct AVM code on the first try.

- [Algorand agent skills (GitHub)](#)
- [AI resources Algorand Dev Portal](#)

---

## 7. Development Environment: AlgoKit

AlgoKit is the all-in-one toolkit for Algorand development: project scaffolding, LocalNet, typed clients, and deployment. Recommended flow: build on LocalNet, then test on TestNet.

- [AlgoKit quick start](#)
- [AlgoKit CLI reference](#)

---

## 8. TestNet Essentials: Explorer & Faucets

You'll need test ALGO (for fees) and test USDC (the payment token for x402). Use Lora to inspect your transactions and the faucets below to fund your wallets.

- [Lora: Algorand TestNet explorer](#)
- [Lora TestNet faucet (ALGO)](#)
- [Circle faucet (TestNet USDC)](#)

---

## 9. Project Ideas

The best x402 projects are products where forcing users to create an account, subscribe, or set up billing would slow everything down.

If a user or AI agent should be able to pay once, get access, and move on, x402 is a strong fit.

Build one of these ideas, or use the pattern to create your own.

### Data products
- **Crypto prices, weather, sports scores, or flight status:** Charge per API call instead of requiring a monthly subscription.
- **IoT sensor readings:** Let devices monetize data when it is consumed by users, apps, or agents.
- **Research datasets:** Sell access to individual rows, time ranges, or queries instead of the full dataset.
- **Premium data feeds:** Gate proprietary market, logistics, or analytics data behind x402 payments.

### AI services
- **LLM completions:** Charge per request, per token, or by model tier.
- **Image or video generation:** Return the generated result only after payment is completed.
- **Embedding or classification APIs:** Monetize a fine-tuned model without building a full billing system.
- **RAG search over private documents:** Let users or agents pay per query instead of requiring a user seat.

### MCP servers and agent tools
- **Payment-gated MCP tools:** Expose a tool that AI agents can call and pay for automatically.
- **Premium context providers:** Build an MCP server that sells access to proprietary data, search, or specialized knowledge.
- **Agent tool endpoints:** Create APIs designed for agents, where the agent pays for the result instead of using OAuth, subscriptions, or API keys.

### Access and digital goods
- **Content unlock:** Reveal an article, PDF, video, or download link after a single payment.
- **License keys or signed JWTs:** Issue access credentials on demand after payment.
- **Secrets vault:** Store encrypted content and release the decryption key only after payment.

### Infrastructure and automation
- **Pay-per-job compute:** Wrap a GPU, CPU, or data-processing job behind x402. The job starts after payment is confirmed.
- **Webhook relay:** Let an agent pay to register a callback, then trigger it when a specific event occurs.
- **API usage credits:** Let users or agents buy one-time access to a service without creating a billing account.

### Consumer and creator apps
- **Tipping infrastructure:** Let creators accept micropayments directly through an endpoint.
- **Digital item unlocks:** Let users pay once to unlock an in-app item, file, or digital experience.

---

Happy hacking!
