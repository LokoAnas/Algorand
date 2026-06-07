import { useState, useEffect, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./ContractPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const QUICK_ADDRESSES = [
  { label: "Seller-A", envKey: "VITE_SELLER_A_ADDRESS" },
  { label: "Seller-B", envKey: "VITE_SELLER_B_ADDRESS" },
];

function FieldRow({ label, value, mono, accent }) {
  const displayVal = value === null || value === undefined ? "—" : String(value);
  return (
    <div className={styles.fieldRow}>
      <span className={styles.fieldLabel}>{label}</span>
      <span
        className={`${styles.fieldValue} ${mono ? styles.mono : ""}`}
        style={accent ? { color: accent } : undefined}
      >
        {displayVal}
      </span>
    </div>
  );
}

function SignalBar({ label, value, color }) {
  const pct = Math.min(Math.max(Number(value) || 0, 0), 100);
  return (
    <div className={styles.signalRow}>
      <span className={styles.signalLabel}>{label}</span>
      <div className={styles.signalTrack}>
        <div className={styles.signalFill} style={{ width: `${pct}%`, background: color }} />
      </div>
      <span className={styles.signalVal}>{pct}</span>
    </div>
  );
}

export default function ContractPage() {
  const [global, setGlobal]       = useState(null);
  const [agent, setAgent]         = useState(null);
  const [address, setAddress]     = useState("");
  const [inputVal, setInputVal]   = useState("");
  const [loadingGlobal, setLG]    = useState(false);
  const [loadingAgent, setLA]     = useState(false);
  const [globalErr, setGlobalErr] = useState(null);
  const [agentErr, setAgentErr]   = useState(null);

  const fetchGlobal = useCallback(async () => {
    setLG(true);
    setGlobalErr(null);
    try {
      const res = await fetch(`${MW}/api/admin/contract`);
      const d = await res.json();
      if (d.error) throw new Error(d.error);
      setGlobal(d);
    } catch (err) {
      setGlobalErr(err.message);
    } finally {
      setLG(false);
    }
  }, []);

  const fetchAgent = useCallback(async (addr) => {
    if (!addr) return;
    setLA(true);
    setAgentErr(null);
    setAgent(null);
    try {
      const res = await fetch(`${MW}/api/admin/contract/agent/${encodeURIComponent(addr)}`);
      const d = await res.json();
      if (d.error) throw new Error(d.error);
      setAgent(d);
      setAddress(addr);
    } catch (err) {
      setAgentErr(err.message);
    } finally {
      setLA(false);
    }
  }, []);

  useEffect(() => { fetchGlobal(); }, [fetchGlobal]);

  function handleLookup(e) {
    e.preventDefault();
    const trimmed = inputVal.trim();
    if (trimmed.length === 58) fetchAgent(trimmed);
  }

  const SIGNAL_META = [
    { key: "finality",    label: "Finality Rate",          color: "#10b981" },
    { key: "diversity",   label: "Counterparty Diversity", color: "#3b82f6" },
    { key: "decay",       label: "Time-Weighted",          color: "#8b5cf6" },
    { key: "endorsement", label: "Endorsement",            color: "#f59e0b" },
    { key: "dispute",     label: "Dispute Ratio",          color: "#ef4444" },
  ];

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <h1 className={styles.title}>Contract Inspector</h1>
        <button className={styles.refreshBtn} onClick={fetchGlobal} disabled={loadingGlobal}>
          {loadingGlobal ? "Loading…" : "↻ Refresh"}
        </button>
      </div>

      {/* ── Global state ───────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Global State</h2>
        {globalErr && <div className={styles.errorBanner}>⚠ {globalErr}</div>}
        {global && (
          <div className={styles.card}>
            <div className={styles.twoCol}>
              <FieldRow label="App ID"      value={global.app_id}    accent="#f59e0b" />
              <FieldRow label="Creator"     value={global.creator}   mono />
              <div className={styles.boxCountRow}>
                <FieldRow label="Agent Boxes" value={global.box_count} accent="#10b981" />
                <InfoTip text="Each registered agent gets one AVM box (32-byte key = their public key). Box count = total agents who have ever transacted through this contract." position="right" />
              </div>
              <FieldRow label="Network"     value={import.meta.env.VITE_NETWORK || "testnet"} />
            </div>
            {global.global_state && Object.keys(global.global_state).length > 0 && (
              <div className={styles.rawState}>
                <span className={styles.rawTitle}>Raw Global Keys</span>
                {Object.entries(global.global_state).map(([k, v]) => (
                  <FieldRow key={k} label={k} value={v} mono />
                ))}
              </div>
            )}
          </div>
        )}
      </section>

      {/* ── Agent lookup ───────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Agent Record Lookup</h2>

        <div className={styles.quickBtns}>
          {QUICK_ADDRESSES.map(q => {
            const addr = import.meta.env[q.envKey] || "";
            return (
              <button
                key={q.label}
                className={styles.quickBtn}
                onClick={() => { setInputVal(addr); fetchAgent(addr); }}
                disabled={!addr}
                title={addr || "Address not configured"}
              >
                {q.label}
              </button>
            );
          })}
        </div>

        <form className={styles.lookupForm} onSubmit={handleLookup}>
          <input
            className={styles.lookupInput}
            value={inputVal}
            onChange={e => setInputVal(e.target.value)}
            placeholder="Algorand address (58 chars)…"
            maxLength={58}
            spellCheck={false}
          />
          <button
            type="submit"
            className={styles.lookupBtn}
            disabled={inputVal.trim().length !== 58 || loadingAgent}
          >
            {loadingAgent ? "Loading…" : "Inspect"}
          </button>
        </form>

        {agentErr && <div className={styles.errorBanner}>⚠ {agentErr}</div>}

        {agent && (
          <div className={styles.agentWrap}>
            <div className={agent.caution_flag ? styles.agentGridDanger : styles.agentGrid}>
              {/* Left col — core fields */}
              <div className={styles.card}>
                <span className={styles.cardTitle}>Core Record</span>
                <FieldRow label="Address"        value={`${agent.address.slice(0,10)}…${agent.address.slice(-8)}`} mono />
                <FieldRow label="Score"          value={agent.score}            accent="#f59e0b" />
                <FieldRow label="Tier"           value={agent.tier}             accent="#14b8a6" />
                <FieldRow label="Fee Rate"       value={`${(agent.fee_rate * 100).toFixed(2)}%`} />
                <FieldRow label="Settlements"    value={agent.settlement_count} />
                <FieldRow label="Disputes"       value={agent.dispute_count} />
                <FieldRow label="Total Volume"   value={`${(agent.total_volume / 1_000_000).toFixed(2)} ALGO`} />
                <FieldRow label="Last Block"     value={agent.last_update_block} mono />
                <FieldRow label="Caution Flag"   value={agent.caution_flag ? "YES" : "no"} accent={agent.caution_flag ? "#ef4444" : undefined} />
                <FieldRow label="Source"         value={agent._source} />
              </div>

              {/* Right col — stake + attestations */}
              <div className={styles.card}>
                <span className={styles.cardTitle}>Stake</span>
                <FieldRow label="ALGO Staked"   value={`${agent.stake?.algo_staked?.toFixed(2) ?? 0} ALGO`} accent="#f59e0b" />
                <FieldRow label="xALGO Balance" value={`${agent.stake?.xalgo_balance?.toFixed(4) ?? 0} xALGO`} />

                <span className={styles.cardTitle} style={{ marginTop: 16 }}>Attestations</span>
                <FieldRow label="EURO Attested"      value={agent.attestations?.euro_attested      ? "YES" : "no"} accent={agent.attestations?.euro_attested      ? "#10b981" : undefined} />
                <FieldRow label="Sandbox Certified"  value={agent.attestations?.sandbox_certified  ? "YES" : "no"} accent={agent.attestations?.sandbox_certified  ? "#10b981" : undefined} />
                <FieldRow label="Genesis Member"     value={agent.attestations?.genesis            ? "YES" : "no"} accent={agent.attestations?.genesis            ? "#8b5cf6" : undefined} />
                {agent.attestations?.genesis_expiry_block > 0 && (
                  <FieldRow label="Genesis Expiry" value={agent.attestations.genesis_expiry_block} mono />
                )}
              </div>
            </div>

            {/* Signals */}
            {agent.signals && Object.keys(agent.signals).length > 0 && (
              <div className={`${styles.card} ${styles.signalsCard}`}>
                <span className={styles.cardTitle}>Signal Breakdown</span>
                {SIGNAL_META.map(s => (
                  <SignalBar
                    key={s.key}
                    label={s.label}
                    value={(agent.signals[s.key] ?? 0)}
                    color={s.color}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
