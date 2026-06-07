# AgentID — Developer Resource Links

> Complete reference index of documentation, tooling, SDKs, standards, and ecosystem resources needed to build the AgentID Proof-of-Excellence Protocol for the Algorand Builders Berlin x402 Hackathon (June 6–7, 2026).
>
> **How to use this file:** Every section includes a short summary of what you'll find inside the link. Where the destination is a documentation site, a GitHub repo, or a spec index, the note **"⚠️ Crawl inside this link"** appears — those pages contain navigation trees, sub-pages, and code examples that are far more valuable than the landing page text alone.

---

## Table of Contents

1. [x402 Protocol — Core Resources](#1-x402-protocol--core-resources)
2. [Algorand x402 Implementation (GoPlausible / AVM)](#2-algorand-x402-implementation-goplausible--avm)
3. [Algorand Developer Portal & Getting Started](#3-algorand-developer-portal--getting-started)
4. [AlgoKit — The Primary Build Tool](#4-algokit--the-primary-build-tool)
5. [AVM Smart Contracts — Language & Compiler](#5-avm-smart-contracts--language--compiler)
6. [AVM Smart Contract Storage — Box Storage](#6-avm-smart-contract-storage--box-storage)
7. [Atomic Transaction Groups](#7-atomic-transaction-groups)
8. [ARC Standards — Algorand Requests for Comment](#8-arc-standards--algorand-requests-for-comment)
9. [Algorand SDKs](#9-algorand-sdks)
10. [Block Explorers & Network Tools](#10-block-explorers--network-tools)
11. [Folks Finance — xALGO & DeFi Integration (Bonus Track)](#11-folks-finance--xalgo--defi-integration-bonus-track)
12. [Bazaar Discovery Layer](#12-bazaar-discovery-layer)
13. [Coinbase AgentKit & CDP](#13-coinbase-agentkit--cdp)
14. [Decentralized Identity (DID) & Agent Identity](#14-decentralized-identity-did--agent-identity)
15. [Algorand Agentic Commerce Ecosystem](#15-algorand-agentic-commerce-ecosystem)
16. [Hackathon-Specific Resources](#16-hackathon-specific-resources)
17. [Community & Support](#17-community--support)

---

## 1. x402 Protocol — Core Resources

### [x402.org — Official Homepage](https://www.x402.org)
The canonical homepage for the x402 payment protocol. Contains links to the whitepaper, working demos, GitHub, and documentation. Start here for the big picture before diving into implementation docs.
> ⚠️ Crawl inside this link — links to all primary resources including the spec, GitBook docs, and live demos.

---

### [Coinbase x402 GitHub Repository](https://github.com/coinbase/x402)
The official open-source monorepo for x402. Contains the protocol spec, reference implementations in TypeScript and Go, the `exact` payment scheme, the `upto` scheme spec, SDK packages (`@x402/core`, `@x402/express`, `@x402/axios`, `@x402/evm`), and a full `specs/` directory. This is the ground truth for the protocol wire format.
> ⚠️ Crawl inside this link — the `specs/` subfolder contains the full x402 specification and individual payment scheme definitions. The `README.md` maps every folder in the repo.

---

### [x402 Protocol Specification (GitHub)](https://github.com/coinbase/x402/blob/main/specs/x402-specification.md)
The machine-readable, implementation-agnostic protocol spec. Defines payment requirements format, payment payload structure, facilitator interface, and core message schemas. Essential reading before writing any x402 middleware.
> ⚠️ Crawl inside this link — follow links to individual scheme specs (`specs/schemes/`) for the `exact` scheme that AgentID middleware must implement.

---

### [x402 GitBook — Community Documentation](https://x402.gitbook.io/x402)
Community-owned, credibly neutral documentation for x402. Covers core concepts, Bazaar discovery layer, how-it-works flows, integration guides, and FAQ. More approachable than the raw spec for quick orientation.
> ⚠️ Crawl inside this link — use the left nav to access the Bazaar section, integration examples, and the payment flow diagrams.

---

### [Coinbase Developer Docs — x402 Overview](https://docs.cdp.coinbase.com/x402/welcome)
Coinbase's official developer documentation for x402. Covers the CDP facilitator (free tier: 1,000 tx/month), supported networks (Base, Polygon, Arbitrum, World, Solana), payment schemes, seller/buyer flows, and Bazaar integration. The CDP facilitator is what most x402 implementations run against.
> ⚠️ Crawl inside this link — sub-pages cover the `exact` scheme in depth, the facilitator API surface, and integration quickstarts.

---

### [x402 Roadmap (GitHub)](https://github.com/coinbase/x402/blob/main/ROADMAP.md)
The official x402 protocol roadmap. Shows what has shipped (Bazaar discovery, v2 multi-chain support) and what is in progress (usage-based `upto` payments, additional payment flows). Useful for pitch framing around where the ecosystem is heading.

---

### [Awesome x402 — Curated Ecosystem Index](https://github.com/Merit-Systems/awesome-x402)
A curated, community-maintained list of x402 ecosystem projects, tools, SDKs, MCP integrations, and adjacent standards. Includes projects like AgentStatus, x402Scan, AgentZone, MoltPe, and ZK proof generators. Use this to find what has already been built — important for scoping what AgentID adds that doesn't already exist.
> ⚠️ Crawl inside this link — the README is the full index. Filter for trust/identity/reputation projects specifically.

---

### [Coinbase — Introducing x402 (Launch Blog)](https://www.coinbase.com/developer-platform/discover/launches/x402)
The original Coinbase launch announcement for x402 (May 2025). Lists founding partner integrations (Anthropic/MCP, NEAR AI, Apexti, Fewsats, Cred Protocol). Useful background for the pitch narrative about how x402 ecosystem emerged.

---

## 2. Algorand x402 Implementation (GoPlausible / AVM)

### [GoPlausible x402-AVM Documentation Index (GitHub)](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/README.md)
The reference implementation and documentation hub for x402 on Algorand (AVM), built by GoPlausible in collaboration with the Algorand Foundation. This is the **primary technical reference** for building on x402 on Algorand. Covers the `x402-avm` Python and TypeScript packages, the Algorand-specific CAIP2 identifiers, the AVM exact payment scheme, fee abstraction via atomic groups, and the Bazaar extension.
> ⚠️ Crawl inside this link — the README links to separate documentation pages for Python, TypeScript, FastAPI, Flask, Express, Hono, and AVM-level examples. These sub-pages contain working code snippets for every integration pattern.

---

### [GoPlausible — x402 AVM Python Examples (FastAPI)](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/python/x402-avm-fastapi-examples-python.md)
Step-by-step code examples for protecting FastAPI endpoints with x402 payment requirements on Algorand. Includes environment variable setup, route configuration, USDC amounts, and Algorand receiver address patterns. This is the fastest path to a working seller agent in Python.

---

### [GoPlausible — x402 AVM Python Examples (Flask)](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/python/x402-avm-flask-examples-python.md)
The same integration patterns as the FastAPI guide but for Flask. Useful if your demo agent backend uses Flask.

---

### [GoPlausible — x402 AVM-Level Python Examples](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/python/x402-avm-avm-examples-python.md)
Low-level AVM mechanism usage: how to set up an `x402Facilitator`, register the `exact_avm_facilitator`, configure signers, and handle fee abstraction via Algorand atomic groups. This is the layer where payment tx + score_update tx get composed into an atomic group — **critical for the AgentID core integration**.

---

### [GoPlausible — x402 AVM Extensions & Bazaar (Python)](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/python/x402-avm-extensions-examples-python.md)
How to add Bazaar discovery metadata to your x402-protected API in Python. Shows how to declare input/output schemas, enable `discoverable: true`, and register resource descriptions that appear in the Algorand Bazaar catalog. Relevant for making AgentID-queried services discoverable.

---

### [GoPlausible — x402 AVM TypeScript Express Examples](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/typescript/x402-avm-express-examples.md)
Express.js middleware integration for x402 on Algorand in TypeScript. Covers `paymentMiddleware`, route configuration, dynamic pricing, multiple routes, fee abstraction setup, and the paywall UI. The breaking change note (v2 → v2.6+: algosdk replaced by `@algorandfoundation/algokit-utils@10.0.0-alpha.39`) is important for avoiding dependency conflicts.

---

### [GoPlausible — x402 AVM TypeScript Hono Examples](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/typescript/x402-avm-hono-examples.md)
x402 integration for Hono (a lightweight framework ideal for Cloudflare Workers). Useful if the demo server is deployed on edge infrastructure.

---

### [GoPlausible — x402 AVM TypeScript Core Examples](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/typescript/x402-avm-core-examples.md)
The framework-agnostic core: `x402ResourceServer`, `HTTPFacilitatorClient`, `registerExactAvmScheme`, and route configuration types in TypeScript. Use this when building custom server-side payment handling that isn't tied to Express or Hono.

---

### [GoPlausible — x402 AVM TypeScript AVM Examples](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/typescript/x402-avm-avm-examples.md)
Low-level TypeScript: `FacilitatorAvmSigner` interface, `@txnlab/use-wallet` compatibility, `getAlgodClient`, `signTransaction`, `simulateTransactions`, `sendTransactions`, and `waitForConfirmation`. The layer directly below Express/Hono where atomic transaction groups are constructed.

---

### [GoPlausible — x402 AVM TypeScript Extensions & Bazaar](https://github.com/GoPlausible/.github/blob/main/profile/algorand-x402-documentation/typescript/x402-avm-extensions-examples.md)
TypeScript version of Bazaar discovery registration, plus a preview of the `signInWithX` identity extension (in development). Contains a complete end-to-end example registering an Algorand-gated weather API with Bazaar metadata.

---

### [x402 Facilitator API Documentation (GoPlausible)](https://facilitator.goplausible.xyz/docs)
The live API documentation for the GoPlausible Algorand-native x402 facilitator. This is the facilitator the Algorand Bazaar integration runs through. Essential for understanding the `/verify` and `/settle` endpoints that the AgentID middleware will call.
> ⚠️ Crawl inside this link — the rendered Swagger/OpenAPI docs contain all endpoint schemas, request/response formats, and error codes.

---

## 3. Algorand Developer Portal & Getting Started

### [Algorand Developer Portal — Main Hub](https://dev.algorand.co)
The rebuilt official developer documentation hub for Algorand. Covers everything: accounts, transactions, assets, smart contracts, consensus, AlgoKit, AVM, and ARC standards. The primary reference site for all Algorand development.
> ⚠️ Crawl inside this link — use the left sidebar navigation to reach box storage, atomic groups, ABI, and smart contract costs/constraints. The portal replaced the old `developer.algorand.org` site.

---

### [Portal Guide & AI Tools](https://dev.algorand.co/getting-started/portal-guide)
How to use the developer portal itself, including the AI assistant integration and navigation guide. Start here if you're new to the portal structure.

---

### [Why Algorand?](https://dev.algorand.co/getting-started/why-algorand)
A concise technical overview of Algorand's key properties: instant finality, sub-cent fees, 10,000 TPS, atomic transaction groups, and AVM capabilities. Useful for the pitch's technical differentiation section.

---

### [Algorand x402 Agentic Commerce — Developers Page](https://algorand.co/agentic-commerce/x402/developers)
Algorand Foundation's developer-facing page for the x402 agentic commerce stack. Links to the reference implementation docs, the live facilitator, Bazaar integration, and sign-up for x402 workshops.

---

### [Algorand x402 Ecosystem Overview](https://algorand.co/agentic-commerce/x402)
The full Algorand x402 ecosystem page. Lists the core stack components (GoPlausible reference impl, MCP integration, A2A/AP2 protocol, Akita wallet ARC-58), partner projects, and the developer quick-start path. The most complete single-page view of what is already built.
> ⚠️ Crawl inside this link — the "ecosystem components" and "partner projects" sections show what is already in production, avoiding duplicate work.

---

## 4. AlgoKit — The Primary Build Tool

### [Intro to AlgoKit — Developer Portal](https://dev.algorand.co/algokit/algokit-intro)
AlgoKit is the one-stop CLI and toolchain for Algorand development. Covers Algorand Python and TypeScript smart contract development, LocalNet, deployment automation, AVM debugger, and IDE integration. The quickest path from zero to a deployed testnet contract.
> ⚠️ Crawl inside this link — the left nav exposes CLI reference, project templates, AlgoKit Utils (Python + TypeScript), and the AVM debugger.

---

### [AlgoKit Quick Start Guide (Old Portal)](https://developer.algorand.org/docs/get-details/algokit/tutorials/intro/)
Step-by-step: install AlgoKit, scaffold a Python smart contract project, start LocalNet, build, and deploy. Includes VS Code integration and the `algokit init` workflow. Complementary to the new portal guide.

---

### [AlgoKit CLI GitHub Repository](https://github.com/algorandfoundation/algokit-cli)
The AlgoKit CLI source code and documentation. Contains `docs/tutorials/intro.md` with a complete developer walkthrough. The repo is also where issues and feature requests are tracked.
> ⚠️ Crawl inside this link — `docs/` subfolder has detailed references for every CLI command and project template.

---

### [AlgoKit Examples Gallery](https://examples.dev.algorand.co)
Interactive, launchable examples for AlgoKit projects. Includes a Python Hello World smart contract example with a GitHub Codespace button — the fastest way to get a working dev environment without any local setup.

---

### [Interactive AlgoKit Code Tutorials](https://tutorials.dev.algorand.co)
Guided, interactive code tutorials for building on Algorand with AlgoKit. Use these during the first 2 hours of the hackathon to verify your setup is correct before writing AgentID-specific code.

---

### [AlgoKit AVM Debugger — Developer Portal](https://dev.algorand.co/algokit/avm-debugger/)
How to use the VS Code AVM debugger to step through smart contract execution, inspect stack values, and debug TEAL programs. Covers Simulate Traces (JSON execution data without on-chain deployment). Critical for debugging the score computation logic.

---

## 5. AVM Smart Contracts — Language & Compiler

### [Algorand Python — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/languages/python/)
Complete guide to writing Algorand smart contracts in Python using the Puya compiler. Covers ARC4 contracts, subroutines, storage types, inner transactions, and the `algokit init -t python` workflow. The primary language reference for writing the AgentID registry contract.
> ⚠️ Crawl inside this link — sub-pages cover specific language features, ARC-4 encoding, and the PuyaPy compiler architecture.

---

### [Algorand Python Documentation (PuyaPy Compiler Docs)](https://algorandfoundation.github.io/puya/)
The formal documentation for the PuyaPy compiler. Covers language principles, storage (box, local, global), ARC-4 contracts, inner transactions, and cryptographic tools. The authoritative reference for everything the Algorand Python language supports and does not support.
> ⚠️ Crawl inside this link — the `lg-storage.html` page covers box storage with code examples, and `lg-arc4.html` covers ARC-4 encoding in depth.

---

### [Box Storage in Algorand Python (PuyaPy)](https://algorandfoundation.github.io/puya/lg-storage.html)
The exact Python code for using `Box`, `BoxMap`, and `BoxRef` in AVM contracts. Includes the `BoxMap(Account, String, key_prefix=b"a_")` pattern, reading/writing, and raw `op.Box.*` operations. Direct reference for the AgentID per-agent state storage design.

---

### [ARC-4 in Algorand Python](https://algorandfoundation.github.io/puya/lg-arc4.html)
How to write ARC-4 compliant contracts in Algorand Python: `ARC4Contract` base class, `@abimethod` decorator, ARC-4 data types (UInt, String, Struct, Array), encoding rules, and `ARC32`/`ARC56` application spec auto-generation. Every AgentID contract method needs to be ARC-4 compliant for Bazaar integration.

---

### [Smart Contracts Overview — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/overview/)
Conceptual overview of Algorand smart contracts: the AVM, approval programs, clear state programs, inner transactions, and how apps interact with accounts and assets. The mental model page before diving into code.

---

### [Smart Contract Costs & Constraints — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/costs-constraints/)
Opcode budget limits, maximum state sizes, fee calculations, and AVM execution constraints. **Read this before designing the score computation logic** — the lazy checkpointing design is required precisely because of opcode budget limits documented here.
> ⚠️ Crawl inside this link — contains the opcode budget table, contract size limits, and minimum balance requirement formulas.

---

### [AVM Opcodes Overview — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/opcodes-overview/)
Reference for AVM opcodes, stack operations, and their opcode costs. Relevant for estimating the compute cost of the score formula and designing the staleness-window cache to stay within budget.

---

### [Algorand Python Testing Library (PyPI)](https://pypi.org/project/algorand-python-testing/0.4.1b1)
The `algorand-python-testing` package for offline unit testing of Algorand Python contracts. Emulates AVM behavior without a network connection. Use this to test scoring logic before deploying to testnet — essential for the 36-hour timeline.

---

## 6. AVM Smart Contract Storage — Box Storage

### [Box Storage — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/storage/box/)
The complete box storage reference: how boxes work, `box_create`/`box_put`/`box_get`/`box_replace`/`box_del` opcodes, minimum balance requirements (MBR formula: `2500 + 400 × (key_size + box_size)` microAlgos), 32KB size limit per box, and the `boxes` reference array in transactions. This is the storage layer AgentID uses for per-agent state.
> ⚠️ Crawl inside this link — the MBR calculation section is essential for estimating the ALGO cost of storing agent records at scale.

---

### [Smart Contract Storage Overview — Developer Portal](https://dev.algorand.co/concepts/smart-contracts/storage/overview/)
Compares global storage, local storage, and box storage with use-case guidance. Box storage is the right choice for AgentID's per-agent ledger because it has no per-user opt-in requirement and supports unbounded agent counts.

---

### [Box Storage Article (Medium / Algorand)](https://medium.com/algorand/what-are-you-putting-in-your-box-fea2f3f4520b)
An accessible explainer on box storage written by the Algorand team. Covers the Alice/Bob photo example, cost model, and why boxes enable per-entity dynamic state. Good background before the technical reference.

---

## 7. Atomic Transaction Groups

### [Atomic Transaction Groups — Developer Portal](https://dev.algorand.co/concepts/transactions/atomic-txn-groups/)
The definitive guide to atomic transaction groups on Algorand: how group IDs are computed, the 16-transaction limit, AlgoKit Utils examples in Python and TypeScript, use cases (DEX trades, circular payments, pooled fees), and why atomicity is a **native protocol feature** (not an application-layer guarantee). This is the technical justification for "payment + score_update in the same block."
> ⚠️ Crawl inside this link — the code examples show exactly how to compose, group, sign, and submit a multi-transaction atomic group using AlgoKit Utils.

---

### [Atomic Transfers — Old Developer Portal](https://developer.algorand.org/docs/get-details/atomic_transfers/)
The original atomic transfers guide with code examples in all SDKs and `goal` CLI. Still useful for Python and JavaScript code snippets for grouping, signing, and submitting transactions.

---

### [Atomic Transaction Composer — Old Developer Portal](https://developer.algorand.org/docs/get-details/atc/)
The `AtomicTransactionComposer` (ATC) is the high-level SDK abstraction for building atomic groups that include ABI method calls. The ATC handles argument encoding and reference array management automatically. Use this when the score_update tx is an ABI method call on the AgentID contract.

---

### [Transactions Overview — Developer Portal](https://dev.algorand.co/concepts/transactions/overview/)
Overview of all Algorand transaction types: payment, asset transfer, asset config, application call, keyreg, and state proofs. The AtomicGroup for AgentID combines a payment/asset-transfer tx (USDC) and an application call tx (score_update).

---

## 8. ARC Standards — Algorand Requests for Comment

### [ARC Standards Hub — Developer Portal](https://dev.algorand.co/arc-standards/guideline/)
The index of all published Algorand ARCs with category guidelines. Contains links to ARC-0001 (wallet transaction signing), ARC-0004 (ABI), ARC-0032 (application spec), ARC-0056 (extended app description), and many others. **Start here before writing the AgentID ARC proposal** to understand what format and scope are expected.
> ⚠️ Crawl inside this link — the category guidelines explain what each ARC category covers, which determines where AgentID fits in the ARC numbering and review process.

---

### [ARC-0004 — Application Binary Interface](https://dev.algorand.co/arc-standards/arc-0004/)
The canonical ARC-4 specification: method encoding, data type encoding rules, ABI method signatures, and routing requirements. Every AgentID contract method must conform to this to be callable from Bazaar API endpoints and third-party integrators.
> ⚠️ Crawl inside this link — the encoding section defines exactly how `uint64`, `address`, `string`, and `tuple` types are packed on the wire.

---

### [ARC-0032 — Application Specification](https://dev.algorand.co/arc-standards/arc-0032/)
Extends ARC-4 to include a full application specification (`arc32.json`): ABI methods, state schema, default argument sources, and struct definitions. The PuyaPy compiler auto-generates this file. AgentID's `arc32.json` is what Bazaar uses to describe the trust layer API.

---

### [ARC-0056 — Extended App Description](https://dev.algorand.co/arc-standards/arc-0056/)
The next-generation application spec format (superseding ARC-32 in future tooling). Adds source map integration, type interfaces, and template variable support. The PuyaPy compiler generates `arc56.json` alongside `arc32.json`.

---

### [ARCs GitHub Repository](https://github.com/algorandfoundation/ARCs)
The source repository for all Algorand ARCs. Contains `ARCs/arc-XXXX.md` files for every published ARC. If you want to understand any existing ARC in detail, or study the format for submitting AgentID as a new ARC, read the source files here.
> ⚠️ Crawl inside this link — the `ARCs/` subfolder contains every ARC specification. Study ARC-0004 and ARC-0032 source files for the exact format to follow in an AgentID ARC proposal.

---

## 9. Algorand SDKs

### [Algorand Python SDK (algosdk) — ReadTheDocs](https://py-algorand-sdk.readthedocs.io/en/latest/)
Full API reference for `py-algorand-sdk` (`algosdk`). Covers account generation, transaction construction, signing, atomic group composition, algod client, indexer client, and asset/app calls. The low-level Python SDK used under AlgoKit Utils.
> ⚠️ Crawl inside this link — the full module reference has every class and method signature. Use when AlgoKit Utils doesn't expose a needed low-level operation.

---

### [py-algorand-sdk GitHub](https://github.com/algorand/py-algorand-sdk)
Source code and README for the Python SDK. Includes installation, example code, and contribution guidelines. The `algosdk` package on PyPI (`pip install py-algorand-sdk`).

---

### [algosdk JavaScript SDK Documentation](https://algorand.github.io/js-algorand-sdk/)
Full API reference for the `algosdk` JavaScript/TypeScript SDK. The foundation under `@x402-avm/avm` and AlgoKit Utils TypeScript. Use when building the buyer/seller demo agents in TypeScript.
> ⚠️ Crawl inside this link — covers `AtomicTransactionComposer`, `ABIMethod`, `makeApplicationCallTxnFromObject`, and all transaction types.

---

### [AlgoKit Utils Python — Developer Portal](https://developer.algorand.org/docs/get-details/algokit/utils/py/)
High-level Python utilities wrapping `algosdk`. Covers `sendGroupOfTransactions`, `sendAtomicTransactionComposer`, account management, and typed app clients. Significantly reduces boilerplate compared to raw `algosdk`.

---

## 10. Block Explorers & Network Tools

### [Lora — AlgoKit Live Explorer](https://lora.algokit.io)
The official AlgoKit block explorer. Supports LocalNet, TestNet, and MainNet. Features: block/transaction/account/asset inspection, atomic group visualization, App Lab (deploy and call ARC-4 contracts via UI), and Transaction Wizard. This is **Panel C of the demo setup** — show live atomic group hashes here during the pitch.
> ⚠️ Crawl inside this link — the App Lab feature lets you interact with any deployed ARC-4 contract by uploading its `arc32.json`. Use this to demonstrate AgentID score reads live during the demo.

---

### [Lora Overview — Developer Portal](https://dev.algorand.co/algokit/lora/overview/)
The official documentation for Lora: features, how to launch it (`algokit explore`), and how it integrates with LocalNet. Read this to understand the App Lab and Transaction Wizard features before the demo.

---

### [Lora GitHub Repository](https://github.com/algorandfoundation/algokit-lora)
Source code for Lora. Useful if you need to understand its internals or run a local build.

---

### [Pera Algorand Explorer](https://explorer.perawallet.app/)
Alternative production block explorer. Shows transactions, accounts, assets, and smart contracts. Good fallback if Lora is unavailable during the demo.

---

### [Testnet Dispenser (AlgoKit CLI)](https://bank.testnet.algorand.network/)
The Algorand TestNet dispenser. Fund test accounts with TestNet ALGO for demo agent seeding. Also accessible via `algokit dispenser` CLI command.

---

### [Awesome Algorand — Curated Developer Resources](https://github.com/awesome-algorand/awesome-algorand)
The community-maintained index of all Algorand developer tools, explorers, SDKs, DeFi protocols, wallets, and example projects. Use this to discover existing ecosystem tooling and avoid reinventing what already exists.
> ⚠️ Crawl inside this link — filter the `README.md` for "explorers", "smart contract tools", and "DeFi" sections.

---

## 11. Folks Finance — xALGO & DeFi Integration (Bonus Track)

### [Folks Finance Documentation](https://docs.folks.finance)
The full documentation for Folks Finance: xALGO liquid staking, lending pools, Ultraswap, Folks Router, official SDKs, and contract addresses. This is the entry point for the Folks Finance $1,000 bonus track integration (Mechanism 3: Liquidity Staking with xALGO yield).
> ⚠️ Crawl inside this link — the left sidebar has `Developer → Official SDKs` and `Developer → Contracts` sections with the addresses and ABI needed to integrate xALGO staking into the AgentID endorsement contract.

---

### [xALGO Liquid Staking — Folks Finance Docs](https://docs.folks.finance/functionalities/xalgo-liquid-staking)
Specific documentation for xALGO: how liquid staking works, the xALGO/ALGO exchange rate mechanics, yield accrual, and the contract interface for staking and unstaking. Required reading before integrating xALGO into AgentID's Mechanism 3 staking.

---

### [Folks Finance Algorand Hackathon Repository (GitHub)](https://github.com/Folks-Finance/algorand-hackathon)
Folks Finance's official hackathon resources. Describes the xALGO challenge (build an oracle smart contract in Algorand Python/Puya), lists pre-requisites, and provides the technical brief for the xALGO integration challenge. Read to understand exactly what the Folks Finance judges want to see.

---

### [Folks Finance App — xALGO Live](https://app.folks.finance/liquid-staking)
The live xALGO staking interface. Use this to understand the user experience and verify testnet xALGO availability before building the staking integration.

---

## 12. Bazaar Discovery Layer

### [CDP Bazaar — Coinbase Developer Documentation](https://docs.cdp.coinbase.com/x402/bazaar)
Coinbase's documentation for the x402 Bazaar discovery layer. Covers: paginated catalog endpoint (`GET /v2/x402/discovery/resources`), semantic search (`GET /v2/x402/discovery/search`), quality-based ranking, MCP server interface, and how sellers get listed. Understand this to know how AgentID trust scores could be surfaced as quality signals in Bazaar search results.
> ⚠️ Crawl inside this link — the MCP server section is especially relevant: Bazaar exposes an MCP server that AI agents use to discover paid endpoints, which is exactly where AgentID trust queries would be injected.

---

### [x402 GitBook — Bazaar Discovery Layer](https://x402.gitbook.io/x402/core-concepts/bazaar-discovery-layer)
The community documentation for Bazaar: `/list` endpoint, auto-listing via CDP facilitator, seller listing instructions, and FAQ. More concise than the CDP docs, good for a quick mental model of how discovery works.

---

### [Coinbase Launch — x402 Bazaar (Sept 2025)](https://www.coinbase.com/developer-platform/discover/launches/x402-bazaar)
The announcement post for the Bazaar launch. Explains the vision: "like a search engine for agents." Includes the first listed projects (Prixe stock price API, image generation endpoints). Good context for the pitch narrative.

---

### [Algorand — x402 for Developers](https://algorand.co/agentic-commerce/x402/developers)
Algorand Foundation's developer page for the full x402 stack, including the Algorand-native facilitator with Bazaar integration. Links to reference implementation documentation and contact for partnership.

---

## 13. Coinbase AgentKit & CDP

### [Coinbase AgentKit Documentation](https://docs.cdp.coinbase.com/agent-kit/welcome)
The official AgentKit documentation. AgentKit is the toolkit enabling AI agents to interact with blockchain networks (wallet management, onchain capabilities, CDP SDK integration). Understanding AgentKit's trust requirements is core to the AgentID adoption pitch.
> ⚠️ Crawl inside this link — sub-pages cover supported frameworks (LangChain, OpenAI Agents SDK), wallet providers, and action providers.

---

### [Coinbase AgentKit GitHub](https://github.com/coinbase/agentkit)
The open-source AgentKit repository. Python and TypeScript packages, LangChain integration, OpenAI Agents SDK support, and CDP SDK foundation. Useful for understanding the agent architecture that AgentID trust scores would slot into.

---

### [CDP — x402 Core Concepts: How It Works](https://docs.cdp.coinbase.com/x402/core-concepts/how-it-works)
Coinbase's technical deep-dive into the x402 payment flow: the request-response cycle, payment authorization, settlement, and the role of the facilitator. Required reading for understanding the exact points where AgentID trust middleware intercepts.

---

## 14. Decentralized Identity (DID) & Agent Identity

### [Algorand Foundation — DIF Membership Announcement](https://algorand.co/blog/algorand-foundation-joins-decentralized-identity-foundation-to-advance-digital-identity-standards)
Algorand Foundation joined the Decentralized Identity Foundation (DIF) and built `did:algo` — a DID method on Algorand conforming to the W3C DID Spec. Relevant context for the AgentID schema design: agent DIDs can be Algorand addresses compatible with the `did:algo` method.

---

### [W3C Decentralized Identifiers (DID) Core Spec](https://www.w3.org/TR/did-core/)
The W3C standard for Decentralized Identifiers. Defines the DID syntax, DID documents, DID methods, and verification methods. The AgentID schema stores agent DIDs — this spec defines what a valid DID looks like and what properties it carries.
> ⚠️ Crawl inside this link — Section 3 (DID syntax) and Section 5 (DID documents) are the most relevant for schema design.

---

### [Agent Identity URI Scheme (arXiv Paper)](https://arxiv.org/pdf/2601.14567)
Academic paper on topology-independent agent naming and capability-based discovery for multi-agent systems. Analyses the fundamental problem that current systems (A2A, FIPA, MCP, LangChain) conflate identity with location. Useful academic background for explaining why AgentID's behavioral-identity approach is architecturally correct.

---

## 15. Algorand Agentic Commerce Ecosystem

### [Algorand x402 Ecosystem Blog — Unlocking the Agentic Commerce Era](https://algorand.co/blog/x402-unlocking-the-agentic-commerce-era)
The Algorand Foundation's narrative on why Algorand is the right settlement layer for x402: predictable performance, composable smart contracts, instant finality, stablecoin support, zero downtime, 10,000 TPS, and native atomic transaction grouping. Contains the exact technical arguments for the pitch's "why Algorand" section.

---

### [Algorand February 2026 Ecosystem Update (Genfinity)](https://genfinity.io/2026/03/03/algorand-february-2026-ecosystem-update/)
Third-party summary of the February 2026 Algorand ecosystem update. Confirms: x402 spec merged with Coinbase, Algorand facilitator live, Bazaar marketplace live, AlgoKit updates, and the upcoming AlgoKit 4.0 launch. Good context snapshot for where the ecosystem stands going into the hackathon.

---

### [x402 Ideathon Berlin Recap (Algorand Blog)](https://algorand.co/blog/x402-ideathon-berlin-recap-web3-builders-exploring-agentic-commerce)
Recap of the March 5, 2026 x402 Ideathon at 42 Berlin (the same venue as the June hackathon). 45 builders, 15 teams, GoPlausible sponsoring. Useful for understanding what has already been explored by the Berlin builder community, and what approaches were common (to differentiate AgentID).

---

### [Algorand 2025 Roadmap Blog](https://algorand.co/blog/algorands-2025-roadmap-building-for-real-world-use)
The Algorand Foundation's 2025 roadmap: P2P gossip network, xGov community grants, staking rewards, post-quantum resilience, and agentic commerce as a strategic pillar. Sets the context for why the Algorand team put "Trust" on their public wishlist.

---

### [Algorand 2025 Ecosystem Highlights](https://algorand.co/blog/2025-on-algorand-2025-ecosystem-highlights)
Year-in-review for Algorand 2025: mainnet launches, DeFi milestones, identity integrations, and the x402 rollout. Demonstrates the ecosystem momentum that the hackathon is building on.

---

## 16. Hackathon-Specific Resources

### [Algorand Builders Berlin — Hackathon Page](https://algorand.co/hackathon-upcoming)
The official hackathon resources page from Algorand Foundation. Includes pre-hackathon resources, technical preparation guides, and links to all required tooling. Check here for any last-minute updates to prize tracks, judging criteria, or schedule.
> ⚠️ Crawl inside this link — the "Get ready with these resources" section links to specific preparation materials for the hackathon.

---

### [DoraHacks — x402 Berlin Ideathon Archive](https://dorahacks.io/hackathon/x402-berlin-ideathon-0326/team)
The DoraHacks page from the March ideathon. Lists the 15 submitted teams and their project ideas. **Critical competitive intelligence** — read all 15 BUIDLs to understand what approaches have already been explored and ensure AgentID doesn't duplicate anything.
> ⚠️ Crawl inside this link — click into each submitted BUIDL to read project descriptions and identify any reputation/trust-adjacent ideas.

---

### [Luma — x402 Ideathon Event Page](https://luma.com/x402-ideathon)
The original Ideathon event agenda. Lists the 5-part agenda, speakers (Marco Podien / Pera Wallet for x402 tech, Ram Srigiri / Algorand Growth Lab for pitch guidance), and time allocation. Useful for understanding what framing Algorand uses when presenting x402 to builders.

---

## 17. Community & Support

### [Algorand Developer Discord](https://discord.gg/algorand)
The primary developer community channel. The AlgoKit team, Algorand Foundation DevRel, and community members are active. Post technical questions about AlgoKit, AVM constraints, or x402 integration issues during the hackathon.

---

### [Algorand Developer Portal — GitHub](https://github.com/algorandfoundation/devportal)
The open-source repository for the developer portal itself. Useful for contributing documentation improvements or verifying that portal content is current.

---

### [Algorand Foundation — GitHub Organization](https://github.com/algorandfoundation)
The GitHub organization hub for all Algorand Foundation open-source projects: AlgoKit CLI, algokit-lora, ARCs repository, Puya compiler, smart contract examples, and more.
> ⚠️ Crawl inside this link — browse the pinned repositories to find any new tooling or examples that were released after the knowledge cutoff.

---

### [Algorand Developer Portal — Old Portal](https://developer.algorand.org)
The legacy developer documentation site. Still contains some content not yet migrated to `dev.algorand.co`, including detailed ATC usage, older SDK examples, and some ecosystem project listings. Use as a fallback when the new portal doesn't have what you need.

---

### [Algonode — Free RPC Nodes](https://algonode.io)
Free, public Algorand RPC nodes for TestNet and MainNet (`testnet-api.algonode.cloud`, `mainnet-api.algonode.cloud`). Use these in the demo setup and middleware configuration to avoid needing a locally running node during the pitch.

---

*Document generated June 4, 2026 for the Algorand Builders Berlin x402 Hackathon (June 6–7, 2026).*
*Covers all resources needed to build AgentID as described in `agentid_refined_masterplan.md` and `agentid_point11_demo_strategy.md`.*
