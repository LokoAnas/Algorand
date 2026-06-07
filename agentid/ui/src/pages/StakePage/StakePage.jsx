import { useState, useEffect, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./StakePage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

function StatCard({ label, value, unit, accent, note }) {
  return (
    <div className={styles.statCard} style={{ borderTopColor: accent }}>
      <span className={styles.statLabel}>{label}</span>
      <div className={styles.statValue}>
        <span className={styles.statNum} style={{ color: accent }}>{value}</span>
        {unit && <span className={styles.statUnit}>{unit}</span>}
      </div>
      {note && <span className={styles.statNote}>{note}</span>}
    </div>
  );
}

export default function StakePage() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);
  const [lastRun, setLastRun] = useState(null);

  const fetchStake = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/stake`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const d = await res.json();
      if (d.error) throw new Error(d.error);
      setData(d);
      setLastRun(new Date().toLocaleTimeString());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchStake(); }, [fetchStake]);

  function truncate(addr) {
    if (!addr) return "—";
    return `${addr.slice(0, 10)}…${addr.slice(-8)}`;
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <div className={styles.titleRow}>
            <h1 className={styles.title}>xALGO Monitor</h1>
            <InfoTip text="xALGO is Folks Finance's liquid staking token. When you stake ALGO, you receive xALGO in return. The xALGO balance grows as yield accrues. AgentID reads this stake on-chain as a trust signal — agents with more skin in the game are less likely to misbehave." position="bottom" />
          </div>
          <p className={styles.subtitle}>Seller-A staking position on Folks Finance</p>
        </div>
        <div className={styles.headerRight}>
          {lastRun && <span className={styles.lastRun}>Updated: {lastRun}</span>}
          <button
            className={styles.refreshBtn}
            onClick={fetchStake}
            disabled={loading}
          >
            {loading ? "Loading…" : "↻ Refresh"}
          </button>
        </div>
      </div>

      {error && (
        <div className={styles.errorBanner}>⚠ {error}</div>
      )}

      {data && (
        <>
          {/* ── Status banner ──────────────────────────────────────────────── */}
          <div className={`${styles.statusBanner} ${data.active ? styles.statusActive : styles.statusInactive}`}>
            <span className={`${styles.statusDot} ${data.active ? styles.dotActive : styles.dotInactive}`} />
            <div>
              <span className={styles.statusLabel}>
                {data.active ? "Stake Active — Earning Yield" : "No Active Stake"}
              </span>
              <span className={styles.statusAddr}>
                {truncate(data.address)}
                {data.address && (
                  <a
                    href={`https://lora.algokit.io/testnet/account/${data.address}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles.addrLink}
                  >
                    ↗
                  </a>
                )}
              </span>
            </div>
          </div>

          {/* ── Stat cards ─────────────────────────────────────────────────── */}
          <div className={styles.statGrid}>
            <StatCard
              label="ALGO Staked"
              value={data.algo_staked.toFixed(2)}
              unit="ALGO"
              accent="#f59e0b"
              note="Locked in Folks Finance xALGO pool"
            />
            <StatCard
              label="xALGO Balance"
              value={data.xalgo_balance.toFixed(4)}
              unit="xALGO"
              accent="#8b5cf6"
              note="Liquid staking receipt token"
            />
            <StatCard
              label="Current APY"
              value={data.apy_pct.toFixed(1)}
              unit="%"
              accent="#10b981"
              note="Folks Finance estimated yield"
            />
            {/* InfoTip alongside APY */}
            <StatCard
              label="Estimated Yield"
              value={data.yearly_yield_algo.toFixed(2)}
              unit="ALGO / yr"
              accent="#3b82f6"
              note={`Based on ${data.algo_staked.toFixed(0)} ALGO at ${data.apy_pct}% APY`}
            />
          </div>

          {/* ── Narrative block ────────────────────────────────────────────── */}
          <div className={styles.narrative}>
            <h2 className={styles.narrativeTitle}>Demo Talking Point</h2>
            <p className={styles.narrativeText}>
              Seller-A has staked{" "}
              <strong>{data.algo_staked.toFixed(0)} ALGO</strong> into Folks Finance,
              earning approximately{" "}
              <strong>{data.apy_pct}% APY</strong> in passive yield —
              that's <strong>~{data.yearly_yield_algo.toFixed(2)} ALGO per year</strong>.
              Unlike a simple lockup, the xALGO receipt token is liquid and composable.
              The AgentID protocol reads this stake directly from on-chain box storage,
              adding it as a confidence signal: agents with skin in the game are
              measurably less likely to misbehave.
            </p>
          </div>
        </>
      )}

      {!data && !error && !loading && (
        <div className={styles.emptyState}>Click Refresh to load stake data.</div>
      )}
    </div>
  );
}
