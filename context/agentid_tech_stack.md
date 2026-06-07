# AgentID — Tech Stack, Languages & Frameworks

> Complete reference of every technology choice for the AgentID Proof-of-Excellence Protocol.
> Organized by project layer. Each choice includes the reason it was selected, what it does in the AgentID context, and the install command or import path.

---

## Table of Contents

1. [Layer 1 — Smart Contract (On-Chain)](#1-layer-1--smart-contract-on-chain)
2. [Layer 2 — x402 Middleware](#2-layer-2--x402-middleware)
3. [Layer 3 — Demo Agents (Buyer + Seller)](#3-layer-3--demo-agents-buyer--seller)
4. [Layer 4 — Frontend (Reputation Card UI)](#4-layer-4--frontend-reputation-card-ui)
5. [Layer 5 — AI / LLM Layer (AWS Bedrock)](#5-layer-5--ai--llm-layer-aws-bedrock)
6. [Layer 6 — Dev Toolchain & Infrastructure](#6-layer-6--dev-toolchain--infrastructure)
7. [Layer 7 — Testing](#7-layer-7--testing)
8. [Dependency Install Summary](#8-dependency-install-summary)

---

## 1. Layer 1 — Smart Contract (On-Chain)

This is the AVM registry contract: `register_agent`, `record_settlement`, `read_score`, `stake_on_agent`, `slash_stake`, `file_dispute`, `set_sandbox_certified`, `genesis_initialize`. Everything that touches the Algorand blockchain lives here.

---

### Language: Algorand Python (via PuyaPy compiler)

**Why:** Algorand Python is a semantically and syntactically compatible, typed Python language that compiles to AVM bytecode via the PuyaPy compiler. It is the officially preferred and most mature smart contract language on Algorand as of 2026. It works with standard Python tooling (pytest, mypy, VS Code), auto-generates ARC-32/ARC-56 application spec files on compile (required for Bazaar integration), and has the most complete GoPlausible examples.

**What it does in AgentID:** The entire on-chain scoring engine, box storage layout (per-agent ledger), lazy checkpoint cache, Signal 1–5 formula, genesis initialization, xALGO staking calls, dispute filing, and Readiness Certificate flag — all written in Algorand Python.

**Install:**
```bash
pip install algorand-python
```

**Compiler (invoked via AlgoKit):**
```bash
algokit compile python contract.py
```

**Key imports:**
```python
from algopy import (
    ARC4Contract, BoxMap, GlobalState, LocalState,
    Txn, Global, arc4, itxn, op
)
```

---

### Compiler: PuyaPy (via AlgoKit)

**Why:** PuyaPy is the multi-stage optimizing compiler that takes Algorand Python and produces AVM bytecode. It is invoked automatically by `algokit compile` and produces:
- `.teal` approval and clear-state programs
- `arc32.json` application specification (for Bazaar and Lora App Lab)
- `arc56.json` extended app description (for typed client generation)

**Install:** Bundled with AlgoKit. No separate install required.

---

### Toolchain: AlgoKit CLI

**Why:** AlgoKit is the one-stop development tool for Algorand. It manages: project scaffolding (`algokit init`), LocalNet (Docker-based local blockchain), compilation, deployment, typed client generation, and the Lora explorer launcher. It is the official Algorand Foundation tool and the fastest path from zero to deployed testnet contract.

**Install:**
```bash
# macOS
brew install algorandfoundation/tap/algokit

# Windows / Linux
pipx install algokit
```

**Key commands:**
```bash
algokit init                    # scaffold new project
algokit localnet start          # start local Algorand network
algokit compile python contract.py  # compile to AVM
algokit deploy                  # deploy to testnet/mainnet
algokit explore                 # open Lora block explorer
```

---

### SDK (Python, on-chain interaction): py-algorand-sdk (algosdk)

**Why:** The official low-level Python SDK for Algorand. Used for constructing and signing transactions, composing atomic groups, calling contract ABI methods, and reading on-chain state. AlgoKit Utils wraps this for common patterns, but raw `algosdk` is needed for custom atomic group construction (payment tx + score_update tx in the same group).

**Install:**
```bash
pip install py-algorand-sdk
```

**Key imports:**
```python
from algosdk import account, transaction, encoding
from algosdk.v2client import algod, indexer
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer, TransactionWithSigner
)
```

---

### SDK (Python, higher-level): algokit-utils-py

**Why:** AlgoKit Utils Python provides higher-level abstractions over `algosdk`: typed app clients (auto-generated from `arc32.json`), `send_group_of_transactions`, account management, and sensible defaults for deployment and calls. Reduces boilerplate significantly for the 36-hour timeline.

**Install:**
```bash
pip install algokit-utils
```

**Key imports:**
```python
from algokit_utils import (
    AlgorandClient, ApplicationClient, get_algod_client
)
```

---

## 2. Layer 2 — x402 Middleware

This is the HTTP interceptor layer: receives x402 payment requests, queries AgentID score, enforces access tiers, applies fee compression, composes the atomic group (payment tx + score_update tx), and processes both USDC and EURO (Quantos) payments.

---

### Language: Python 3.12+

**Why:** You develop primarily in Python. The GoPlausible reference implementation has the most complete and battle-tested Python examples for x402-avm (FastAPI, Flask, AVM-level). Keeping the middleware in Python means one language across the entire backend — contract, middleware, and agents — no context switching.

---

### Web Framework: FastAPI

**Why:** FastAPI is your primary development framework. It matches exactly the GoPlausible FastAPI examples for x402-avm integration (`x402-avm[fastapi,avm]` extra). FastAPI's async support handles the concurrent payment request patterns that x402 requires. Automatic OpenAPI/Swagger docs are generated for free — useful for the Bazaar discovery extension that requires an input/output schema.

**Install:**
```bash
pip install "x402-avm[fastapi,avm,extensions]"
pip install fastapi uvicorn
```

**Core middleware pattern:**
```python
from fastapi import FastAPI
from x402.http.middleware.fastapi import paymentMiddlewareFromConfig
from x402.mechanisms.avm import ALGORAND_TESTNET_CAIP2

app = FastAPI()

app.add_middleware(
    paymentMiddlewareFromConfig,
    facilitator_url="https://facilitator.goplausible.xyz",
    routes={
        "/api/trust/query": {
            "scheme": "exact",
            "network": ALGORAND_TESTNET_CAIP2,
            "pay_to": "YOUR_ALGORAND_ADDRESS",
            "price": "$0.01",
        }
    }
)
```

---

### x402-AVM Package: x402-avm

**Why:** The GoPlausible Python package that extends the base `x402` protocol to support Algorand (AVM). It provides: `x402Facilitator`, `register_exact_avm_facilitator`, `ClientAvmSigner`, Bazaar extension (`declare_discovery_extension`), fee abstraction via atomic groups, and CAIP2 network identifiers for Algorand testnet and mainnet.

**Install:**
```bash
# Full install (FastAPI + AVM + Bazaar extensions)
pip install "x402-avm[fastapi,avm,extensions]"

# Flask alternative
pip install "x402-avm[flask,avm,extensions]"
```

**Key imports:**
```python
from x402 import x402Facilitator
from x402.mechanisms.avm.exact import register_exact_avm_facilitator
from x402.mechanisms.avm import ALGORAND_TESTNET_CAIP2, ALGORAND_MAINNET_CAIP2
from x402.mechanisms.avm.constants import NETWORK_CONFIGS
from x402.extensions.bazaar import (
    declare_discovery_extension,
    bazaar_resource_server_extension,
    OutputConfig,
    BAZAAR,
)
```

---

### ASGI Server: Uvicorn

**Why:** The standard production-grade ASGI server for FastAPI. Required to run the FastAPI middleware server.

**Install:**
```bash
pip install uvicorn[standard]
```

**Run:**
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

### Environment Config: python-dotenv

**Why:** All sensitive values (Algorand receiver address, facilitator URL, USDC/EURO ASA IDs, private key paths) are managed via `.env` file to keep secrets out of code. Standard practice, required by the GoPlausible examples.

**Install:**
```bash
pip install python-dotenv
```

**.env structure:**
```env
AVM_ADDRESS=YOUR_ALGORAND_RECEIVER_ADDRESS_58_CHARS
FACILITATOR_URL=https://facilitator.goplausible.xyz
ALGOD_URL=https://testnet-api.algonode.cloud
ALGOD_TOKEN=
ALGORAND_PRIVATE_KEY=YOUR_BASE64_PRIVATE_KEY
USDC_ASA_ID_TESTNET=10458941
EURO_ASA_ID_TESTNET=YOUR_QUANTOS_EURO_ASA_ID
CONTRACT_APP_ID=YOUR_DEPLOYED_CONTRACT_APP_ID
```

---

## 3. Layer 3 — Demo Agents (Buyer + Seller)

These are the live Python scripts that run during the demo: the buyer agent queries AgentID, enforces access tiers, pays in USDC or EURO, and the seller's score updates atomically.

---

### Language: Python 3.12+

**Why:** Same codebase as the middleware. The buyer and seller agents are Python scripts that use `algosdk` and `algokit-utils` directly to construct and submit atomic groups. Keeping everything in Python eliminates build/runtime overhead during the 36-hour sprint.

---

### HTTP Client: httpx

**Why:** Async HTTP client for Python with a clean API. Used by the buyer agent to make x402 payment requests, handle the 402 response, construct the payment header, and retry with proof. httpx supports both sync and async usage, and handles the 402 payment retry loop cleanly.

**Install:**
```bash
pip install httpx
```

---

### Data Validation: Pydantic v2

**Why:** Pydantic is FastAPI's native data validation layer and is also useful for validating AgentID score responses, x402 payment headers, and contract call return values. Pydantic v2 is significantly faster than v1 and ships with FastAPI by default.

**Install:**
```bash
pip install pydantic
```

---

### Async Task Management: asyncio (stdlib)

**Why:** Python's built-in async framework. The buyer agent runs concurrent payment requests in the concurrency resilience test (Reputation Sandbox Scenario 2). No additional install required.

---

## 4. Layer 4 — Frontend (Reputation Card UI)

The reputation card: input an agent address, see the full score breakdown — all 5 signals as progress bars, tier badge, xALGO stake display, EURO attestation flag, Sandbox certificate badge, settlement and dispute counts.

---

### Framework: React (with Vite)

**Why:** React is your primary frontend framework. Vite provides the fastest possible dev server and build toolchain for React — no webpack overhead. The reputation card is a single-page, data-display component with no complex routing or state management needs beyond a few `useState` hooks.

**Scaffold:**
```bash
npm create vite@latest agentid-ui -- --template react
cd agentid-ui
npm install
```

---

### Algorand Contract Calls from Frontend: algosdk (JS)

**Why:** The reputation card reads score data directly from the Algorand contract via `algod` REST API. The JS algosdk (`algosdk` npm package) handles: algod client instantiation, box storage reads, and ARC-4 ABI decoding of the score struct returned by `read_score`.

**Install:**
```bash
npm install algosdk
```

**Usage pattern:**
```javascript
import algosdk from 'algosdk';

const algodClient = new algosdk.Algodv2(
  '',
  'https://testnet-api.algonode.cloud',
  ''
);

// Read agent score from box storage
const boxValue = await algodClient
  .getApplicationBoxByName(APP_ID, agentAddressBytes)
  .do();
```

---

### Styling: Tailwind CSS

**Why:** Utility-first CSS that produces clean, professional UI without writing custom stylesheets. The reputation card's progress bars, tier badge colours, and signal breakdown grid are all built with Tailwind utility classes. No design system overhead — ship fast, look good.

**Install:**
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

---

### Data Fetching: TanStack Query (React Query)

**Why:** Handles the async score-fetching lifecycle cleanly: loading state, error state, cache, and auto-refetch when the agent address changes. Prevents the verbosity of manually managing `useEffect` + `useState` for every contract read.

**Install:**
```bash
npm install @tanstack/react-query
```

---

### Score Visualization: Recharts

**Why:** Signal progress bars and the score history sparkline on the reputation card. Recharts is a composable React chart library built on D3 — works out of the box with React, no canvas configuration required.

**Install:**
```bash
npm install recharts
```

---

### Icons & Tier Badges: Lucide React

**Why:** Clean, consistent icon set for tier badges (shield icons, star icons, check badges). Ships as individual SVG React components — no icon font bloat.

**Install:**
```bash
npm install lucide-react
```

---

## 5. Layer 5 — AI / LLM Layer (AWS Bedrock)

AWS Bedrock provides access to foundation models for any AI-powered behavior inside the demo agents: natural language reasoning, decision-making about which service to call, score interpretation, or dispute analysis.

---

### Cloud Provider: AWS Bedrock

**Why:** You have existing access to AWS Bedrock. Bedrock provides managed access to multiple foundation models (Claude, Llama, Titan, Mistral, Cohere) without needing separate API keys or accounts for each model. The managed infrastructure means no model hosting overhead during the 36-hour sprint.

**Models available on Bedrock relevant to AgentID demo agents:**

| Model | Model ID | Best use in AgentID |
|-------|----------|---------------------|
| Claude Sonnet 4 | `anthropic.claude-sonnet-4-5` | Buyer agent reasoning: "which seller should I trust based on these scores?" |
| Claude Haiku 4 | `anthropic.claude-haiku-4-5` | Fast, cheap routing decisions inside the buyer agent loop |
| Llama 3.3 70B | `meta.llama3-3-70b-instruct-v1:0` | Alternative buyer agent for comparison demos |
| Amazon Titan Text | `amazon.titan-text-premier-v1:0` | Lightweight score summarization for reputation card |

---

### AWS SDK for Python: boto3

**Why:** The official AWS Python SDK. `boto3` with the `bedrock-runtime` client is the standard way to invoke Bedrock models from Python. Your existing AWS credentials and Bedrock access work directly via boto3.

**Install:**
```bash
pip install boto3
```

**Usage pattern (Claude via Bedrock):**
```python
import boto3
import json

bedrock = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-east-1'
)

def query_agent_decision(score_data: dict, available_sellers: list) -> str:
    prompt = f"""
    You are a buyer AI agent making a purchasing decision.
    Available sellers and their AgentID trust scores: {json.dumps(available_sellers)}
    Your minimum acceptable score threshold: 60
    Select the best seller and explain your reasoning briefly.
    """

    response = bedrock.invoke_model(
        modelId='anthropic.claude-haiku-4-5',
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 256,
            "messages": [{"role": "user", "content": prompt}]
        }),
        contentType='application/json',
        accept='application/json'
    )

    result = json.loads(response['body'].read())
    return result['content'][0]['text']
```

---

### Bedrock Converse API (alternative — unified interface)

**Why:** The Bedrock Converse API provides a unified message format across all Bedrock models, removing the need to handle model-specific request schemas. Recommended for the demo agent loop where you may switch between Claude and Llama depending on cost and latency.

```python
response = bedrock.converse(
    modelId='anthropic.claude-haiku-4-5',
    messages=[{
        "role": "user",
        "content": [{"text": prompt}]
    }]
)
decision = response['output']['message']['content'][0]['text']
```

---

### LLM Orchestration (optional, if multi-step agent logic is needed): LangChain

**Why:** If the buyer agent requires multi-step reasoning (e.g., discover services from Bazaar → query AgentID scores → select seller → compose payment → handle dispute), LangChain provides the agent loop, tool definitions, and memory management. LangChain has native Bedrock integration via `langchain-aws`.

**Install:**
```bash
pip install langchain langchain-aws
```

**Usage pattern:**
```python
from langchain_aws import ChatBedrock
from langchain.agents import create_react_agent, AgentExecutor

llm = ChatBedrock(
    model_id="anthropic.claude-haiku-4-5",
    region_name="us-east-1"
)
```

**Note:** LangChain adds complexity. For the 36-hour demo, a simple boto3 loop is faster to build and debug. Use LangChain only if the demo agent logic genuinely requires multi-step tool use.

---

## 6. Layer 6 — Dev Toolchain & Infrastructure

---

### Local Blockchain: AlgoKit LocalNet (Docker)

**Why:** LocalNet is a Docker-based local Algorand network that runs on your machine. It is the standard development environment for Algorand smart contracts. Use it for all contract development and unit testing before deploying to testnet.

**Start:**
```bash
algokit localnet start
algokit explore  # opens Lora connected to LocalNet
```

---

### Testnet RPC: Algonode (free, no API key)

**Why:** Algonode provides free public Algorand TestNet and MainNet RPC nodes. No registration, no API key, no rate limit for development workloads. Use these in `.env` to avoid needing to run your own node.

**Endpoints:**
```
TestNet:  https://testnet-api.algonode.cloud
MainNet:  https://mainnet-api.algonode.cloud
Indexer:  https://testnet-idx.algonode.cloud
```

---

### Block Explorer: Lora (AlgoKit)

**Why:** Official AlgoKit block explorer. Supports LocalNet, TestNet, and MainNet. Provides atomic group visualization, App Lab (deploy and call ARC-4 contracts via UI by uploading `arc32.json`), and Transaction Wizard. Panel C in the demo setup — show live on-chain tx hashes here during the pitch.

**Access:**
```bash
algokit explore          # LocalNet
algokit explore testnet  # TestNet
```

**Or directly:** https://lora.algokit.io

---

### Testnet Faucet: AlgoKit Dispenser

**Why:** Fund testnet accounts with TestNet ALGO during demo seeding. Required to pre-seed Seller-A with 50+ real settlements before the hackathon demo.

**CLI:**
```bash
algokit dispenser --receiver YOUR_TESTNET_ADDRESS --amount 10000000
```

**Web:** https://bank.testnet.algorand.network

---

### Dependency Management: pip + requirements.txt (or Poetry)

**Why:** Standard Python dependency management. For the 36-hour sprint, a flat `requirements.txt` is the simplest approach. Poetry is the alternative if you prefer lockfiles and virtual environment management built-in.

**requirements.txt (backend):**
```
algorand-python>=2.0.0
algokit-utils>=3.0.0
py-algorand-sdk>=2.9.0
x402-avm[fastapi,avm,extensions]>=1.0.0
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
httpx>=0.28.0
pydantic>=2.9.0
python-dotenv>=1.0.0
boto3>=1.35.0
pytest>=8.0.0
algorand-python-testing>=0.4.0
```

---

### Version Control: Git + GitHub

**Why:** Required for open-source submission and ARC process. The hackathon submission should include a public GitHub repository with the contract source, middleware, agents, and UI. Judges will look at the code.

**Repository structure:**
```
agentid/
├── contracts/          # Algorand Python smart contracts
│   └── agentid.py
├── middleware/         # FastAPI x402 middleware
│   ├── main.py
│   └── agentid_client.py
├── agents/             # Buyer and seller demo agents
│   ├── buyer_agent.py
│   └── seller_agent.py
├── ui/                 # React reputation card
│   └── src/
├── tests/              # pytest + algorand-python-testing
├── .env.example
├── requirements.txt
└── README.md
```

---

## 7. Layer 7 — Testing

---

### Smart Contract Unit Testing: algorand-python-testing

**Why:** The `algorand-python-testing` package emulates AVM behavior offline — no network connection required. Use it to unit test all five scoring signal calculations, the lazy checkpoint cache, the xALGO staking mechanics, and the dispute rule logic before deploying to LocalNet. Essential for the 36-hour timeline: find bugs in seconds, not minutes.

**Install:**
```bash
pip install algorand-python-testing
```

**Usage pattern:**
```python
from algopy_testing import algopy_testing_context
from contracts.agentid import AgentIDContract

def test_finality_rate_signal():
    with algopy_testing_context() as ctx:
        contract = AgentIDContract()
        contract.record_settlement(
            agent=ctx.any.account(),
            amount=ctx.any.uint64(1_000_000),
            counterparty=ctx.any.account(),
            settled=True
        )
        score = contract.read_score(ctx.any.account())
        assert score > 0
```

---

### API + Integration Testing: pytest + httpx

**Why:** pytest is the standard Python test runner. `httpx` has a built-in `TestClient` that works with FastAPI for testing the x402 middleware endpoints without starting a real server.

**Install:**
```bash
pip install pytest pytest-asyncio httpx
```

---

## 8. Dependency Install Summary

### Python Backend (all layers)
```bash
pip install \
  algorand-python \
  algokit-utils \
  py-algorand-sdk \
  "x402-avm[fastapi,avm,extensions]" \
  fastapi \
  "uvicorn[standard]" \
  httpx \
  pydantic \
  python-dotenv \
  boto3 \
  langchain \
  langchain-aws \
  pytest \
  pytest-asyncio \
  algorand-python-testing
```

### AlgoKit CLI
```bash
# macOS
brew install algorandfoundation/tap/algokit

# Windows / Linux
pipx install algokit
```

### React Frontend
```bash
npm create vite@latest agentid-ui -- --template react
cd agentid-ui
npm install algosdk recharts lucide-react @tanstack/react-query
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

---

## Quick Reference: Layer → Language → Framework

| Layer | Language | Primary Framework / Tool |
|-------|----------|--------------------------|
| Smart Contract | Algorand Python | PuyaPy compiler via AlgoKit |
| x402 Middleware | Python 3.12+ | FastAPI + x402-avm[fastapi,avm] |
| Demo Agents | Python 3.12+ | httpx + algosdk + boto3 (Bedrock) |
| AI Reasoning (agents) | Python 3.12+ | AWS Bedrock (boto3 / LangChain-AWS) |
| Frontend (Reputation Card) | TypeScript / JSX | React + Vite + Tailwind + Recharts |
| Contract Interaction (frontend) | JavaScript | algosdk (npm) |
| Local Blockchain | — | AlgoKit LocalNet (Docker) |
| Testnet RPC | — | Algonode (free, no key) |
| Block Explorer | — | Lora (AlgoKit) |
| Contract Unit Tests | Python | algorand-python-testing + pytest |

---

*Document generated June 4, 2026.*
*Companion files: `agentid_final_masterplan.md`, `agentid_dev_resources.md`*
