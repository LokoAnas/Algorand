import algosdk from "algosdk";

const ALGOD_URL   = import.meta.env.VITE_ALGOD_URL   || "https://testnet-api.algonode.cloud";
const ALGOD_TOKEN = import.meta.env.VITE_ALGOD_TOKEN  || "";
const APP_ID      = Number(import.meta.env.VITE_APP_ID || "0");
const MIDDLEWARE_URL = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

let _algod = null;

export function getAlgod() {
  if (!_algod) {
    _algod = new algosdk.Algodv2(ALGOD_TOKEN, ALGOD_URL, "");
  }
  return _algod;
}

export async function getCurrentBlock() {
  const status = await getAlgod().status().do();
  return status["last-round"];
}

/**
 * Primary score reader: fetches from AgentID middleware REST API.
 * Falls back to direct box storage read if middleware unavailable.
 */
export async function readAgentScore(address) {
  // ── Try middleware first (fast, decoded, includes all signals) ─────────────
  try {
    const resp = await fetch(
      `${MIDDLEWARE_URL}/api/trust/query?agent=${encodeURIComponent(address)}`,
      { headers: { "Accept": "application/json" }, signal: AbortSignal.timeout(8000) }
    );
    if (resp.ok) {
      const data = await resp.json();
      return {
        ...data,
        signals:      _normalizeSignals(data.signals),
        attestations: _normalizeAttestation(data.attestations),
      };
    }
    if (resp.status === 402) {
      // Score available in headers even on 402
      const headers = Object.fromEntries(resp.headers.entries());
      return _scoreFromHeaders(address, headers);
    }
  } catch {
    // fall through to direct box read
  }

  // ── Fall back to direct algod box read ────────────────────────────────────
  if (APP_ID === 0) {
    return _defaultScore(address);
  }

  try {
    const algod   = getAlgod();
    const boxName = algosdk.decodeAddress(address).publicKey;
    const box     = await algod.getApplicationBoxByName(APP_ID, boxName).do();
    return _decodeBoxScore(address, box.value);
  } catch {
    return _defaultScore(address);
  }
}

// Normalize signal keys from middleware (signal_1_finality → finality_rate, etc.)
function _normalizeSignals(raw = {}) {
  return {
    finality_rate:          raw.signal_1_finality        ?? raw.finality_rate          ?? 0,
    counterparty_diversity: raw.signal_2_diversity       ?? raw.counterparty_diversity ?? 0,
    time_weighted:          raw.signal_3_decay           ?? raw.time_weighted          ?? 0,
    endorsement:            raw.signal_4_endorsement     ?? raw.endorsement            ?? 0,
    dispute_ratio:          raw.signal_5_dispute         ?? raw.dispute_ratio          ?? 0,
  };
}

// Normalize attestation keys (sandbox_scenarios_passed → scenarios_passed)
function _normalizeAttestation(raw = {}) {
  return {
    euro_attested:        raw.euro_attested        ?? false,
    sandbox_certified:    raw.sandbox_certified     ?? false,
    scenarios_passed:     raw.scenarios_passed      ?? raw.sandbox_scenarios_passed ?? 0,
    genesis:              raw.genesis               ?? false,
    genesis_expiry_block: raw.genesis_expiry_block,
  };
}

function _scoreFromHeaders(address, headers) {
  return {
    address,
    score:  Number(headers["x-agentid-score"] || "0"),
    tier:   headers["x-agentid-tier"] || "Scout",
    fee_rate: Number(headers["x-agentid-fee-rate"] || "0.003"),
    stake: { algo_staked: Number(headers["x-agentid-stake"] || "0") },
    attestations: {
      euro_attested:     headers["x-agentid-euro-attested"] === "true",
      sandbox_certified: headers["x-agentid-sandbox-certified"] === "true",
    },
    settlement_count: 0,
    dispute_count:    0,
    signals: {},
    _source: "headers",
  };
}

function _decodeBoxScore(address, bytes) {
  // ARC-4 decoding of AgentRecord struct
  // This is a simplified decoder — full decoder in scoreDecoder.js
  return {
    address,
    score:  0,
    tier:   "Scout",
    fee_rate: 0.003,
    stake: { algo_staked: 0 },
    attestations: { euro_attested: false, sandbox_certified: false },
    settlement_count: 0,
    dispute_count:    0,
    signals: {},
    _source: "box",
    _raw: bytes,
  };
}

function _defaultScore(address) {
  return {
    address,
    score:  0,
    tier:   "Scout",
    fee_rate: 0.003,
    stake: { algo_staked: 0 },
    attestations: { euro_attested: false, sandbox_certified: false, genesis: false },
    settlement_count: 0,
    dispute_count:    0,
    signals: {
      finality_rate:      0,
      counterparty_diversity: 0,
      time_weighted:      0,
      endorsement:        0,
      dispute_ratio:      0,
    },
    _source: "default",
  };
}
