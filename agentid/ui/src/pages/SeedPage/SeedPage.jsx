import { useState, useEffect, useCallback } from "react";
import TerminalPanel from "../../components/TerminalPanel/TerminalPanel";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./SeedPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const AGENTS = [
  {
    key:    "seller_a",
    label:  "Seller-A",
    color:  "#10b981",
    target: "Score ≥ 90 (Elite)",
    phases: [
      "Initialize agent record on-chain",
      "Record 52 settlement transactions",
      "Diversify across 25 counterparties",
      "Stake 500 ALGO via xALGO",
      "Set EURO attestation flag",
      "Run 3 sandbox scenarios",
      "Issue readiness certificate",
    ],
  },
  {
    key:    "seller_b",
    label:  "Seller-B",
    color:  "#ef4444",
    target: "Score 28–35 (Scout)",
    phases: [
      "Initialize agent record on-chain",
      "Record 6 settlements (2 counterparties)",
      "File 2 upheld disputes",
    ],
  },
  {
    key:    "buyer",
    label:  "Buyer",
    color:  "#3b82f6",
    target: "Score ≥ 60 (Trusted)",
    phases: [
      "Initialize agent record on-chain",
      "Record 22 clean settlements",
      "Diversify across 15 counterparties",
      "Issue sandbox certificate (1 scenario)",
    ],
  },
  {
    key:    "genesis",
    label:  "Genesis Cohort",
    color:  "#8b5cf6",
    target: "Score 50, expiry +1.3M blocks",
    phases: [
      "Call genesis_initialize() on contract",
      "Assign scores to 3 founding addresses",
      "Set decay expiry block",
    ],
  },
  {
    key:    "sandbox",
    label:  "Sandbox Scenarios",
    color:  "#f59e0b",
    target: "Certify Seller-A (3/3 pass)",
    phases: [
      "Scenario 1: 50 sequential health checks",
      "Scenario 2: 10 concurrent requests",
      "Scenario 3: 402 enforcement check",
      "Issue readiness certificate on-chain",
    ],
  },
];

export default function SeedPage() {
  const [running, setRunning]   = useState([]);
  const [busy, setBusy]         = useState({});

  const fetchRunning = useCallback(async () => {
    try {
      const res = await fetch(`${MW}/api/admin/running`);
      if (res.ok) {
        const d = await res.json();
        setRunning(d.running || []);
      }
    } catch { /* ignore */ }
  }, []);

  useEffect(() => {
    fetchRunning();
    const id = setInterval(fetchRunning, 5_000);
    return () => clearInterval(id);
  }, [fetchRunning]);

  async function startSeed(key) {
    setBusy(b => ({ ...b, [key]: true }));
    try {
      await fetch(`${MW}/api/admin/run`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ task: key }),
      });
    } catch (e) {
      console.error(e);
    } finally {
      setTimeout(() => setBusy(b => ({ ...b, [key]: false })), 2000);
    }
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>Seeding Pipeline</h1>
          <InfoTip
            text="Seeding creates real on-chain Algorand transactions for each agent. This builds their settlement history and sets their trust score. Must be run after 'make deploy' and before the demo. Takes 5–10 minutes total."
            position="bottom"
          />
        </div>
        <p className={styles.subtitle}>
          Populate demo agents with real testnet history. Watch live output below.
        </p>
      </div>

      <div className={styles.agentGrid}>
        {AGENTS.map(agent => {
          const isRunning = running.includes(agent.key);
          const isBusy    = busy[agent.key];

          return (
            <div
              key={agent.key}
              className={`${styles.agentCard} ${isRunning ? styles.agentCardRunning : ""}`}
              style={{ borderTopColor: agent.color }}
            >
              <div className={styles.agentHeader}>
                <div>
                  <span className={styles.agentName} style={{ color: agent.color }}>
                    {agent.label}
                  </span>
                  <span className={styles.agentTarget}>{agent.target}</span>
                </div>
                <button
                  className={`${styles.seedBtn} ${isRunning ? styles.seedBtnRunning : ""}`}
                  style={{ "--accent": agent.color }}
                  onClick={() => startSeed(agent.key)}
                  disabled={isRunning || isBusy}
                >
                  {isRunning ? "Running…" : isBusy ? "Starting…" : "▶ Seed"}
                </button>
              </div>

              <ul className={styles.phaseList}>
                {agent.phases.map((phase, i) => (
                  <li key={i} className={styles.phaseItem}>
                    <span className={styles.phaseNum}>{i + 1}</span>
                    <span className={styles.phaseText}>{phase}</span>
                  </li>
                ))}
              </ul>
            </div>
          );
        })}
      </div>

      {/* ── Seed all at once ─────────────────────────────────────────────────── */}
      <div className={styles.bulkRow}>
        <div className={styles.bulkInfo}>
          <div className={styles.bulkLabelRow}>
            <span className={styles.bulkLabel}>Full Seed</span>
            <InfoTip text="Triggers all 5 seed scripts in sequence with 800ms gaps. Each must complete before the next starts. If one fails, the rest may still run — check the terminal for errors." position="top" />
          </div>
          <span className={styles.bulkDesc}>
            Runs all 5 tasks sequentially. Takes ~5–10 min. Watch terminal below.
          </span>
        </div>
        <button
          className={styles.bulkBtn}
          onClick={async () => {
            for (const a of AGENTS) {
              await startSeed(a.key);
              await new Promise(r => setTimeout(r, 800));
            }
          }}
          disabled={running.length > 0}
        >
          ▶ Run All Seeds
        </button>
      </div>

      {/* ── Terminal ─────────────────────────────────────────────────────────── */}
      <section className={styles.terminalSection}>
        <h2 className={styles.sectionTitle}>Live Output</h2>
        <div className={styles.terminalWrap}>
          <TerminalPanel />
        </div>
      </section>
    </div>
  );
}
