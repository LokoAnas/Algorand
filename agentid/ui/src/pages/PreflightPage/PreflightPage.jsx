import { useState, useCallback, useRef } from "react";
import styles from "./PreflightPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

// ── Check definitions ─────────────────────────────────────────────────────────

async function checkMiddleware() {
  const res = await fetch(`${MW}/api/admin/services`, { signal: AbortSignal.timeout(5000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const d = await res.json();
  const total   = d.services?.length ?? 0;
  const healthy = d.services?.filter(s => s.status === "ok").length ?? 0;
  return `${healthy}/${total} services healthy`;
}

async function checkSSE() {
  return new Promise((resolve, reject) => {
    const es = new EventSource(`${MW}/api/stream/terminal`);
    const timer = setTimeout(() => { es.close(); reject(new Error("Timed out (5s)")); }, 5000);
    es.onopen  = () => { clearTimeout(timer); es.close(); resolve("SSE stream reachable"); };
    es.onerror = () => { clearTimeout(timer); es.close(); reject(new Error("EventSource failed")); };
  });
}

function checkEnvVar(key, label) {
  return async () => {
    const val = import.meta.env[key];
    if (!val) throw new Error(`${key} not set`);
    return `${label}: ${val.slice(0, 6)}…`;
  };
}

async function checkSellerAScore() {
  const addr = import.meta.env.VITE_SELLER_A_ADDRESS;
  if (!addr) throw new Error("VITE_SELLER_A_ADDRESS not set");
  const res = await fetch(`${MW}/api/admin/contract/agent/${encodeURIComponent(addr)}`, { signal: AbortSignal.timeout(8000) });
  const d = await res.json();
  if (d.error) throw new Error(d.error);
  if (!d.score || d.score < 10) throw new Error(`Score too low: ${d.score}`);
  return `Score: ${d.score} · Tier: ${d.tier}`;
}

async function checkSellerBScore() {
  const addr = import.meta.env.VITE_SELLER_B_ADDRESS;
  if (!addr) throw new Error("VITE_SELLER_B_ADDRESS not set");
  const res = await fetch(`${MW}/api/admin/contract/agent/${encodeURIComponent(addr)}`, { signal: AbortSignal.timeout(8000) });
  const d = await res.json();
  if (d.error) throw new Error(d.error);
  if (!d.score) throw new Error(`Score: ${d.score ?? 0}`);
  return `Score: ${d.score} · Tier: ${d.tier}`;
}

async function checkBuyerLoop() {
  const res = await fetch(`${MW}/api/admin/running`, { signal: AbortSignal.timeout(5000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const d = await res.json();
  const running = d.running || [];
  if (running.includes("buyer") || running.includes("buyer_loop")) {
    return "Buyer loop active";
  }
  return "Buyer loop not running (start from Control page)";
}

const CHECKS = [
  { key: "middleware",   label: "Middleware reachable",    fn: checkMiddleware },
  { key: "sse",          label: "SSE stream connectable",  fn: checkSSE },
  { key: "contractId",   label: "Contract App ID set",     fn: checkEnvVar("VITE_CONTRACT_APP_ID",   "App") },
  { key: "sellerAAddr",  label: "Seller-A address set",    fn: checkEnvVar("VITE_SELLER_A_ADDRESS",  "Addr") },
  { key: "sellerBAddr",  label: "Seller-B address set",    fn: checkEnvVar("VITE_SELLER_B_ADDRESS",  "Addr") },
  { key: "sellerAScore", label: "Seller-A has score > 10", fn: checkSellerAScore },
  { key: "sellerBScore", label: "Seller-B has score",      fn: checkSellerBScore },
  { key: "buyerLoop",    label: "Buyer loop running",      fn: checkBuyerLoop, warn: true },
];

// ── Component ─────────────────────────────────────────────────────────────────

const IDLE = "idle";
const RUNNING = "running";
const PASS = "pass";
const FAIL = "fail";
const WARN = "warn";

export default function PreflightPage() {
  const [results, setResults] = useState(
    Object.fromEntries(CHECKS.map(c => [c.key, { status: IDLE, msg: "" }]))
  );
  const [busy, setBusy] = useState(false);
  const abortRef = useRef(false);

  const runAll = useCallback(async () => {
    abortRef.current = false;
    setBusy(true);
    setResults(Object.fromEntries(CHECKS.map(c => [c.key, { status: IDLE, msg: "" }])));

    for (const check of CHECKS) {
      if (abortRef.current) break;
      setResults(prev => ({ ...prev, [check.key]: { status: RUNNING, msg: "" } }));
      try {
        const msg = await check.fn();
        setResults(prev => ({
          ...prev,
          [check.key]: { status: check.warn ? WARN : PASS, msg: msg ?? "" },
        }));
      } catch (err) {
        setResults(prev => ({ ...prev, [check.key]: { status: FAIL, msg: err.message } }));
      }
    }

    setBusy(false);
  }, []);

  const allDone    = Object.values(results).every(r => r.status !== IDLE && r.status !== RUNNING);
  const anyFail    = Object.values(results).some(r => r.status === FAIL);
  const allPass    = allDone && !anyFail;

  const statusIcon = (s) => ({ [IDLE]: "○", [RUNNING]: "⟳", [PASS]: "✓", [FAIL]: "✗", [WARN]: "⚠" }[s] ?? "○");

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Demo Preflight</h1>
          <p className={styles.subtitle}>Run all checks 60 seconds before the demo starts.</p>
        </div>
        <button className={styles.runBtn} onClick={runAll} disabled={busy}>
          {busy ? "Checking…" : "▶ Run All Checks"}
        </button>
      </div>

      {allDone && (
        <div className={`${styles.summary} ${allPass ? styles.summaryPass : styles.summaryFail}`}>
          {allPass
            ? "✓ All checks passed — demo is ready."
            : "Some checks failed. Fix issues below before presenting."}
        </div>
      )}

      <div className={styles.checkList}>
        {CHECKS.map(check => {
          const r = results[check.key];
          return (
            <div key={check.key} className={`${styles.checkRow} ${styles[`row_${r.status}`]}`}>
              <span className={`${styles.icon} ${styles[`icon_${r.status}`]}`}>
                {statusIcon(r.status)}
              </span>
              <div className={styles.checkInfo}>
                <span className={styles.checkLabel}>{check.label}</span>
                {r.msg && <span className={styles.checkMsg}>{r.msg}</span>}
              </div>
              {r.status === RUNNING && <span className={styles.spinner} />}
            </div>
          );
        })}
      </div>

      <div className={styles.helpBlock}>
        <h3 className={styles.helpTitle}>If checks fail:</h3>
        <ul className={styles.helpList}>
          <li><strong>Middleware not reachable</strong> — run <code>make dev</code> or <code>uvicorn main:app</code></li>
          <li><strong>Contract App ID not set</strong> — run <code>make deploy</code>, then add <code>VITE_CONTRACT_APP_ID</code> to <code>ui/.env</code></li>
          <li><strong>Addresses not set</strong> — run <code>make wallets</code> and copy addresses to <code>ui/.env</code></li>
          <li><strong>Score too low</strong> — go to Control → Full Reset, or run Seed tasks individually</li>
          <li><strong>Buyer loop not running</strong> — go to Control → Seed Buyer, or start buyer task</li>
        </ul>
      </div>
    </div>
  );
}
