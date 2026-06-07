import { useState, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./DisputesPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const RULE_A = {
  name:   "Rule A — Automatic",
  color:  "#ef4444",
  tip:    "Triggered by the smart contract itself when an agent's dispute_ratio exceeds the protocol threshold. No human action needed. Sets the caution_flag on-chain.",
  steps: [
    "Buyer submits payment + dispute flag in one atomic group",
    "Contract increments dispute_count for the seller",
    "After each settlement, contract recalculates dispute_ratio",
    "If ratio > threshold → caution_flag set, score penalized",
  ],
};

const RULE_B = {
  name:   "Rule B — Manual Review",
  color:  "#f59e0b",
  tip:    "A human (or automated validator) calls admin_set_dispute() on the contract after reviewing evidence off-chain. Can escalate or dismiss a pending dispute.",
  steps: [
    "Deployer wallet calls admin_set_dispute(agent, upheld=True/False)",
    "If upheld: dispute_count++ and score recalculated",
    "If dismissed: no score change, record cleared",
    "Agent can appeal once per 1,000 blocks",
  ],
};

function truncate(addr) {
  if (!addr) return "Not configured";
  return `${addr.slice(0, 8)}…${addr.slice(-6)}`;
}

export default function DisputesPage() {
  const [agents, setAgents]   = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);
  const [attackBusy, setAttackBusy] = useState(false);
  const [attackMsg, setAttackMsg]   = useState(null);

  const fetchDisputes = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/disputes`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const d = await res.json();
      setAgents(d.agents || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  async function launchAttack() {
    setAttackBusy(true);
    setAttackMsg(null);
    try {
      const res = await fetch(`${MW}/api/admin/run`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ task: "attack" }),
      });
      const d = await res.json();
      setAttackMsg(d.ok ? "Attack launched — watch terminal on Admin page." : d.error);
    } catch (err) {
      setAttackMsg(err.message);
    } finally {
      setAttackBusy(false);
    }
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Dispute Manager</h1>
          <p className={styles.subtitle}>
            Live dispute counts per agent and the protocol's two-path resolution mechanism.
          </p>
        </div>
        <div className={styles.headerRight}>
          <button className={styles.refreshBtn} onClick={fetchDisputes} disabled={loading}>
            {loading ? "Loading…" : "↻ Load Data"}
          </button>
        </div>
      </div>

      {error && <div className={styles.errorBanner}>⚠ {error}</div>}

      {/* ── Agent dispute table ───────────────────────────────────────────── */}
      {agents.length > 0 && (
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>
            Agent Dispute Stats
            <InfoTip text="Pulled live from the AgentID contract. dispute_ratio = disputes ÷ settlements. A high ratio suppresses the score via Signal 5." position="right" />
          </h2>
          <div className={styles.tableWrap}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th>Agent</th>
                  <th>Address</th>
                  <th>
                    Score
                    <InfoTip text="Current on-chain trust score (0–100)." position="top" />
                  </th>
                  <th>
                    Disputes
                    <InfoTip text="Number of upheld disputes recorded against this agent." position="top" />
                  </th>
                  <th>
                    Settlements
                    <InfoTip text="Total completed payment settlements." position="top" />
                  </th>
                  <th>
                    Ratio
                    <InfoTip text="disputes ÷ settlements. Protocol threshold is ~0.15. Above this triggers the caution_flag." position="top" />
                  </th>
                </tr>
              </thead>
              <tbody>
                {agents.map(a => {
                  const ratioBad = a.dispute_ratio !== null && a.dispute_ratio > 0.15;
                  return (
                    <tr key={a.key} className={ratioBad ? styles.rowDanger : ""}>
                      <td><span className={styles.agentLabel}>{a.label}</span></td>
                      <td>
                        {a.address
                          ? <a href={`https://lora.algokit.io/testnet/account/${a.address}`} target="_blank" rel="noopener noreferrer" className={styles.addrLink}>
                              {truncate(a.address)}
                            </a>
                          : <em className={styles.na}>not set</em>
                        }
                      </td>
                      <td className={styles.num}>{a.score ?? "—"}</td>
                      <td className={`${styles.num} ${a.dispute_count > 0 ? styles.red : ""}`}>{a.dispute_count}</td>
                      <td className={styles.num}>{a.settlement_count}</td>
                      <td className={`${styles.num} ${ratioBad ? styles.red : ""}`}>
                        {a.dispute_ratio !== null ? a.dispute_ratio.toFixed(3) : "—"}
                        {ratioBad && (
                          <InfoTip text="Ratio exceeds 0.15 threshold — caution_flag may be set. Score penalized via Signal 5." position="left" />
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {agents.length === 0 && !loading && (
        <div className={styles.emptyState}>
          Click "Load Data" to fetch live dispute stats from the contract.
        </div>
      )}

      {/* ── Attack button ──────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Simulate Attack
          <InfoTip text="Runs the dispute_bomber.py script which fires multiple dispute transactions against Seller-A. Used during demo to show the system catching bad behavior in real time." position="right" />
        </h2>
        <div className={styles.attackCard}>
          <div>
            <p className={styles.attackDesc}>
              Launch the dispute bomber against Seller-A. Fires rapid dispute transactions to
              demonstrate Rule A automatic enforcement. Visible immediately on the Demo panel.
            </p>
          </div>
          <button
            className={styles.attackBtn}
            onClick={launchAttack}
            disabled={attackBusy}
          >
            {attackBusy ? "Launching…" : "⚡ Launch Attacker"}
          </button>
        </div>
        {attackMsg && (
          <p className={styles.attackMsg}>{attackMsg}</p>
        )}
      </section>

      {/* ── Rule explanations ─────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Resolution Rules
          <InfoTip text="The AgentID protocol has two paths for dispute resolution: automatic (on-chain math) and manual (deployer review). Both result in on-chain score changes." position="right" />
        </h2>
        <div className={styles.rulesGrid}>
          {[RULE_A, RULE_B].map(rule => (
            <div key={rule.name} className={styles.ruleCard} style={{ borderTopColor: rule.color }}>
              <div className={styles.ruleHeader}>
                <span className={styles.ruleName} style={{ color: rule.color }}>{rule.name}</span>
                <InfoTip text={rule.tip} position="top" />
              </div>
              <ol className={styles.ruleSteps}>
                {rule.steps.map((s, i) => (
                  <li key={i} className={styles.ruleStep}>
                    <span className={styles.ruleNum} style={{ color: rule.color }}>{i + 1}</span>
                    {s}
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
