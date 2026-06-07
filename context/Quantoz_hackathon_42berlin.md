# 30-MIN INTRODUCTION - HACKATHON · 42 BERLIN

## Why we need a EURO for agentic payments

— and how to get started this weekend.

**Erwin Marges**
Quantoz
June 2026

---

**Erwin Marges (NL)**

I develop and launch products —
Lead Agentic Payments at Quantoz.

Erwin@quantoz.com

---

## Slide 2 — THE PROBLEM

### All of it is priced in dollars.

**USDC isn't legal tender in the EU**
It can't be a means of payment for European consumers.

**It needs US banking rails**
On- and off-ramps route through American banks.

**Compliance risk**
Anything touching EU consumers is built on sand.

There is no native programmable euro. Until now.

---

## Slide 3

### A single platform to receive, manage and send digital money

**Digital money**
Stablecoins - via blockchains...
E-money - via virtual accounts..

**Digital money**
Stablecoins - via blockchains...
E-money - via virtual accounts..

**FIAT MONEY**
SEPA, SWIFT, Local, ...

**FIAT MONEY**
SEPA, SWIFT, Local, Visa...

**BANKS**

**YIELD**

**FX**

To digital money

Pay out via traditional rails

**MANAGE**

**SEND**

**RECEIVE**

Quantoz - regulated digital money infrastructure

---

## Slide 4 — REQUIREMENTS

### What a payment system for agents must do

**1 — Works over HTTP**
Agent calls an endpoint, gets a 402, pays, retries. No human, no card form, no OAuth dance.

**2 — Programmable**
Scriptable, rate-limited, scoped per-agent with spending limits.

**3 — No minimum**
€0.01 must be as valid as €100. Micropayments are the point.

**4 — Regulated**
In Europe your payment token needs to be MiCA-compliant — or you're building on sand.

**5 — Instant**
4-second Algorand block times, or off-chain managed accounts. No T+1.

---

## Slide 5 — THE CATCH

### Why neither side solves it alone

**CRYPTO ALONE**

- ETH / BTC are volatile — merchants can't price in them.
- USDC is not EU-regulated.
- Most stablecoins require blockchain knowledge to hold and use.

**BANK RAILS ALONE**

- SEPA settles T+1 — too slow for an agent loop.
- There is no 402-response model.
- Every integration needs a per-merchant API setup.

You need something that looks like a stablecoin to developers and a bank transfer to regulators
That's what we built - and is free to use!

---

## Slide 6 — THE STACK · TOKENS

### Three tokens, one euro

**EURD — MiCA e-money token, on-chain**
The regulated euro on Algorand. Two decimal places. Buy via the Quantoz app after minimal KYC.
ASA 1221682136 · Algorand

**EURQ — On-chain euro stablecoin**
For DeFi and protocol-level use across the Algorand ecosystem.
ASA 2768422954 · Algorand

**EURO — The internal unit**
Inside Quantoz's payment API — instant, off-chain, no blockchain needed. It's just your balance. Use the quantoz wallet app.
Quantoz managed account

---

## Slide 7 — THE STACK · PAYMENT PATHS

### Three paths to get paid

**1 — SHIP TODAY: EURO → EURO**
Both sides on Quantoz managed accounts. Fully off-chain, instant. No blockchain, no wallet.

Agent: withEurPayment(), one API key.
Merchant: create a payment request, verify when paid.

**2 — ON-CHAIN: EURD on Algorand**
Agent pays from its EURO wallet via the Quantoz MCP; the Bridge converts EURO → EURD on-chain to the merchant's Algorand address.

Merchant uses algorand-mcp to settle.
Lands on mainnet in ~4 seconds.

**3 — ⚡ BRIDGE: EURO → Algorand · the Bridge**
Agent only needs an off-chain EURO account. Quantoz auto-converts EURO → EURD and sends it on-chain. The merchant needs zero Quantoz account.

Whichever side you build, you don't need to care about the other's infrastructure — the bridge is invisible to both.

---

## Slide 8 — THE STACK · INFRASTRUCTURE

### Live endpoints & the MCP layer

**ALGORAND X402 FACILITATOR**

- `GET /supported` — what we accept
- `POST /verify` — validate a signed tx, no broadcast
- `POST /settle` — validate + submit to mainnet

`x402algo.ai.quantozpay.com`

**ENDPOINTS**

`api.quantozpay.com` `docs.ai.quantozpay.com`

**CLIENT SIDE — AGENT PAYING**

```
# Pays from the EURO managed-account wallet.
# Handles the full x402 flow automatically.

claude mcp add quantoz -- npx -y @quantoz/mcp
```

**MERCHANT SIDE — SETTLING ON ALGORAND**

```
# Keys in OS keychain, signs settlement tx,
# calls the facilitator /settle endpoint.

claude mcp add algorand-mcp -- npx -y algorand-mcp
```

---

## Slide 9 — LIVE PROOF · MAINNET

### A Claude agent bought a Sailing Weather Forecast.

No sandbox. This already happened on Algorand mainnet — no human touched the payment.

**1** — A Claude agent was pointed at our Skipper Brief Marine Weather shop

**2** — The shop returned HTTP 402 with an Algorand EURD payment requirement.

**3** — Claude paid from its EURO wallet; the Bridge converted EURO → EURD and attached an X-PAYMENT header.

**4** — The facilitator validated the signed tx and submitted it to mainnet.

**5** — Settlement confirmed in ~4 seconds. PDF delivered: HTTP 200.

**CONFIRMED TRANSACTION · ALGORAND MAINNET**

`6XJ6JPJQZZFCIOM6VIWJLRFLWGUVRMQ6NKLMH6FWUOAWAAAVLNPA`

The agent encountered a 402, figured out it was an EURD request, signed autonomously, and got the content. This is what agentic payments look like.

---

## Slide 10 — BUILD THIS WEEKEND

### Three things you can ship this Sunday

**EU CONSUMER PAYMENT AGENT — A personal AI for euro spending**
Grant it a €25/week budget. It pays autonomously for subscriptions, content and API calls — you get a weekly digest.
Path 1 · EURO ↔ EURO

**AGENTIC TICKET BROKER — Buys when your criteria are met**
"Get me 2 tickets if they drop below €150." It watches existing platforms and pays in EURD — with an on-chain receipt.
Or… make your own platform to facilitate ticket sales to agents?
Path 2 · EURD on-chain

**AI Wallet app — Bridge between fiat and x402**
Regulated wallet - for agents. Based on Quantoz API - fully MICA compliant by design.
Fill with real EURO, spend with EURD on algorand.
Path 3 · merchant side

- Agentic B2B procurement
- Micro-royalties for AI training data
- Smart-city micropayments — EV, parking, transit

---

## Slide 11 — GET STARTED

### Ship in under an hour

**1** — Download the Quantoz app → KYC → get your API key + account code.

**2** — `npm install @ever_amsterdam/x402-euro-eurd`

**3** — Wrap fetch on the agent, return a 402 on the merchant. Done.

> ⚠️ We run mainnet only. EURD & EURQ require KYC whitelisting — there's no testnet.

**AGENT — 3 LINES**

```js
import { withEurPayment } from "@ever_amsterdam/x402-euro-eurd";

const fetch = withEurPayment(globalThis.fetch, {
  apiKey: process.env.QUANTOZ_API_KEY,
  fromAccount: process.env.QUANTOZ_ACCOUNT,
});

// Every 402 euro challenge is paid & retried.
```

**MERCHANT — RETURN A 402**

```js
return Response.json({ x402Version: 2, accepts: [{
  scheme: "euro", asset: "EURO", amount: "0.10",
  payTo: "ACC_xxx", paymentRequestCode: pr.code,
}]}, { status: 402 });
```

---

## Slide 12 — PHOTOGRAPH THIS

### Key numbers

| | |
|---|---|
| **EURD ASA ID** | `1221682136` |
| **EURQ ASA ID** | `2768422954` |
| **Facilitator** | `x402algo.ai.quantozpay.com` |
| **Quantoz API** | `api.quantozpay.com` \|\| `https://portal.quantozpay.com/documentation/information` |
| **Docs** | `docs.ai.quantozpay.com` → x402 → Hackathon Guide |
| **Skipper demo** | `skipper.ever-online.com` |
| **Substack (Subscribe!)** | `https://quantozpayments.substack.com/` |

---

## Slide 13

The tools and infrastructure are there. Let's build the euro-native agentic economy.

erwin@quantoz.com

Europalaan 100, 3526 KS Utrecht, The Netherlands

Quantoz.com
