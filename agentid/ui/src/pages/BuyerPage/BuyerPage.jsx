import { useState, useEffect, useCallback } from "react";
import { useSelector } from "react-redux";
import { selectPaymentMode } from "../../store/ui/ui.selectors";
import TerminalPanel from "../../components/TerminalPanel/TerminalPanel";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./BuyerPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

function getBuyerPhases(mode) {
  const isEurd = mode === "eurd";
  return [
    {
      label: "Query seller list",
      tip: "Calls /.well-known/x402 on the seller to discover available services and pricing.",
    },
    {
      label: "Check trust scores",
      tip: isEurd
        ? "Calls /api/trust/query/euro for each discovered seller (EURD, Algorand Mainnet). Compares AgentID score against configured threshold."
        : "Calls /api/trust/query for each discovered seller (USDC, Algorand Testnet). Compares AgentID score against configured threshold.",
    },
    {
      label: "Select best seller",
      tip: "Picks the seller with the highest trust score that also meets the minimum tier requirement.",
    },
    {
      label: "Compose payment group",
      tip: isEurd
        ? "Builds an Algorand atomic transaction group: EURD payment (Quantoz, Mainnet) + score_update call in one indivisible unit."
        : "Builds an Algorand atomic transaction group: USDC payment + score_update call in one indivisible unit.",
    },
    {
      label: "Submit & await receipt",
      tip: isEurd
        ? "Broadcasts the atomic group via Quantoz facilitator on Algorand Mainnet. Waits for confirmation."
        : "Broadcasts the atomic group via GoPlausible facilitator on Algorand Testnet. Waits for confirmation.",
    },
    {
      label: "AWS Bedrock decision",
      tip: "After settlement, the buyer's Claude model processes the received service and decides whether to continue the loop.",
    },
  ];
}

export default function BuyerPage() {
  const mode    = useSelector(selectPaymentMode);
  const isEurd  = mode === "eurd";
  const phases  = getBuyerPhases(mode);

  const [running, setRunning]   = useState(false);
  const [busy, setBusy]         = useState(false);
  const [error, setError]       = useState(null);

  const fetchRunning = useCallback(async () => {
    try {
      const res = await fetch(`${MW}/api/admin/running`);
      if (res.ok) {
        const d = await res.json();
        setRunning((d.running || []).includes("buyer_loop"));
      }
    } catch { /* ignore */ }
  }, []);

  useEffect(() => {
    fetchRunning();
    const id = setInterval(fetchRunning, 5_000);
    return () => clearInterval(id);
  }, [fetchRunning]);

  async function startBuyer() {
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/run`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ task: "buyer_loop" }),
      });
      const d = await res.json();
      if (!d.ok) setError(d.error || "Failed to start");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Buyer Loop Controller</h1>
          <p className={styles.subtitle}>
            Start the autonomous buyer agent. It discovers sellers, checks trust scores,
            and issues x402 micro-payments on Algorand.
          </p>
        </div>
        <InfoTip
          text="The buyer agent runs as an autonomous loop: discover → trust-check → pay → decide → repeat. Uses AWS Bedrock (Claude) for purchase decisions. Requires AWS keys in environment."
          position="bottom"
        />
      </div>

      {/* ── Payment mode banner ────────────────────────────────────────────── */}
      <div className={`${styles.modeBanner} ${isEurd ? styles.modeBannerEurd : styles.modeBannerUsdc}`}>
        <div className={styles.modeBannerLeft}>
          <span className={styles.modeIcon}>{isEurd ? "€" : "$"}</span>
          <div>
            <span className={styles.modeName}>
              {isEurd ? "EURD · Quantoz" : "USDC · Circle"}
            </span>
            <span className={styles.modeNet}>
              {isEurd ? "Algorand Mainnet" : "Algorand Testnet"}
            </span>
          </div>
        </div>
        <span className={styles.modeEndpoint}>
          {isEurd ? "/api/trust/query/euro" : "/api/trust/query"}
        </span>
        <InfoTip
          text={
            isEurd
              ? "Buyer loop will use the EURD payment endpoint on Algorand Mainnet. Requires QUANTOZ_ADDRESS in middleware .env. Toggle payment mode in the nav bar."
              : "Buyer loop will use the USDC payment endpoint on Algorand Testnet. Default mode. Toggle payment mode in the nav bar."
          }
          position="left"
        />
      </div>

      {/* ── Status & controls ──────────────────────────────────────────────── */}
      <div className={styles.controlCard}>
        <div className={styles.statusRow}>
          <span className={`${styles.statusDot} ${running ? styles.dotRunning : styles.dotIdle}`} />
          <span className={styles.statusLabel}>
            {running ? "Buyer loop is running" : "Buyer loop is idle"}
          </span>
          <InfoTip
            text="'Running' means the buyer_agent.py subprocess is active. It will keep looping until manually stopped or it hits an error. All output streams to the terminal below."
            position="right"
          />
        </div>

        <div className={styles.btnRow}>
          <button
            className={`${styles.startBtn} ${running ? styles.startBtnRunning : ""}`}
            onClick={startBuyer}
            disabled={running || busy}
          >
            {running ? "Running…" : busy ? "Starting…" : "▶ Start Buyer Loop"}
          </button>
          <InfoTip
            text="Launches agents/buyer/buyer_agent.py. The process runs in background — output appears in the terminal. Stop by restarting the middleware or killing the process."
            position="right"
          />
        </div>

        {error && <p className={styles.errorMsg}>✗ {error}</p>}
      </div>

      {/* ── Loop phases ────────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Loop Phases
          <InfoTip text="Each iteration of the buyer loop runs through these phases in order. Watch the terminal to see exactly which phase is executing." position="right" />
        </h2>
        <div className={styles.phaseGrid}>
          {phases.map((p, i) => (
            <div key={i} className={styles.phaseCard}>
              <span className={styles.phaseNum}>{i + 1}</span>
              <span className={styles.phaseLabel}>{p.label}</span>
              <InfoTip text={p.tip} position="top" />
            </div>
          ))}
        </div>
      </section>

      {/* ── Prerequisites ─────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Prerequisites
          <InfoTip text="All of these must be in place before the buyer loop will work end-to-end." position="right" />
        </h2>
        <div className={styles.prereqList}>
          {[
            { label: "Seller agent running",       tip: "Start with: cd agents/seller && python seller_agent.py — needs to be on port 8001", ok: null },
            { label: "Middleware running",          tip: "FastAPI on port 8000. Start with: make serve", ok: null },
            { label: "BUYER_ADDRESS configured",   tip: "Set in .env after running make wallets", ok: null },
            { label: "AWS_ACCESS_KEY_ID set",       tip: "Required for Bedrock (Claude) purchase decisions. Set in agents/buyer/.env", ok: null },
            { label: "AWS_SECRET_ACCESS_KEY set",   tip: "Required alongside ACCESS_KEY_ID", ok: null },
            { label: "CONTRACT_APP_ID set",         tip: "Deployed contract ID. Run make deploy first.", ok: null },
          ].map(r => (
            <div key={r.label} className={styles.prereqRow}>
              <span className={styles.prereqDot} />
              <span className={styles.prereqLabel}>{r.label}</span>
              <InfoTip text={r.tip} position="left" />
            </div>
          ))}
        </div>
      </section>

      {/* ── Terminal ────────────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Live Output</h2>
        <div className={styles.terminalWrap}>
          <TerminalPanel />
        </div>
      </section>
    </div>
  );
}
