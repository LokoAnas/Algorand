import { useState, useEffect, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./GenesisPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

function formatDuration(secs) {
  if (!secs || secs <= 0) return "expired";
  const d = Math.floor(secs / 86400);
  const h = Math.floor((secs % 86400) / 3600);
  const m = Math.floor((secs % 3600) / 60);
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
}

function truncate(addr) {
  if (!addr) return "—";
  return `${addr.slice(0, 10)}…${addr.slice(-8)}`;
}

function CountdownRing({ secondsRemaining, totalSeconds }) {
  const pct = totalSeconds > 0 ? Math.max(0, secondsRemaining / totalSeconds) : 0;
  const r = 44;
  const circ = 2 * Math.PI * r;
  const dash = circ * pct;
  const color = pct > 0.5 ? "#8b5cf6" : pct > 0.2 ? "#f59e0b" : "#ef4444";

  return (
    <svg className={styles.ring} viewBox="0 0 100 100" width={100} height={100}>
      <circle cx="50" cy="50" r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="6" />
      <circle
        cx="50" cy="50" r={r} fill="none"
        stroke={color} strokeWidth="6"
        strokeDasharray={`${dash} ${circ}`}
        strokeLinecap="round"
        transform="rotate(-90 50 50)"
        style={{ transition: "stroke-dasharray 0.5s ease" }}
      />
      <text x="50" y="46" textAnchor="middle" fill={color} fontSize="11" fontWeight="700" fontFamily="monospace">
        {formatDuration(secondsRemaining)}
      </text>
      <text x="50" y="60" textAnchor="middle" fill="#6b7280" fontSize="8">
        remaining
      </text>
    </svg>
  );
}

export default function GenesisPage() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);

  const GENESIS_TOTAL_SECONDS = 1_296_000 * 3.9; // ~30 days in seconds

  const fetchGenesis = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/genesis`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const d = await res.json();
      if (d.error) throw new Error(d.error);
      setData(d);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchGenesis();
    const id = setInterval(fetchGenesis, 30_000);
    return () => clearInterval(id);
  }, [fetchGenesis]);

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Genesis Countdown</h1>
          <p className={styles.subtitle}>
            Founding cohort scores, on-chain expiry, and remaining decay window.
          </p>
        </div>
        <div className={styles.headerRight}>
          <InfoTip
            text="Genesis members receive a base score of 50 at protocol launch. This score decays to 0 over ~1.3 million blocks (~30 days). It gives the founding agents a head start without locking in permanent reputation."
            position="bottom"
          />
          <button className={styles.refreshBtn} onClick={fetchGenesis} disabled={loading}>
            {loading ? "Loading…" : "↻ Refresh"}
          </button>
        </div>
      </div>

      {data && (
        <div className={styles.blockInfo}>
          <span>
            Current block: <strong className={styles.blockNum}>{data.current_block.toLocaleString()}</strong>
          </span>
          <InfoTip
            text="Live Algorand testnet block height. Used to calculate how many blocks remain until each genesis score expires. Each block ≈ 3.9 seconds."
            position="right"
          />
        </div>
      )}

      {error && <div className={styles.errorBanner}>⚠ {error}</div>}

      {data?.members && (
        <div className={styles.memberGrid}>
          {data.members.map(m => (
            <div
              key={m.index}
              className={`${styles.memberCard} ${m.active ? styles.cardActive : styles.cardInactive}`}
            >
              <div className={styles.memberHeader}>
                <span className={styles.memberLabel}>Genesis-{m.index}</span>
                <span className={`${styles.activeBadge} ${m.active ? styles.badgeActive : styles.badgeExpired}`}>
                  {m.active ? "ACTIVE" : m.error ? "ERROR" : "EXPIRED"}
                </span>
              </div>

              {m.address ? (
                <>
                  <div className={styles.addrRow}>
                    <span className={styles.addrMono}>{truncate(m.address)}</span>
                    <a
                      href={`https://lora.algokit.io/testnet/account/${m.address}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={styles.loraLink}
                    >
                      Lora ↗
                    </a>
                  </div>

                  <div className={styles.scoreRow}>
                    <div className={styles.scoreBlock}>
                      <span className={styles.scoreLabel}>
                        Current Score
                        <InfoTip text="On-chain score. Starts at 50 for genesis members and decays as blocks pass." position="top" />
                      </span>
                      <span className={styles.scoreNum}>{m.score ?? "—"}</span>
                    </div>
                    <div className={styles.scoreBlock}>
                      <span className={styles.scoreLabel}>
                        Genesis Score
                        <InfoTip text="The initial score assigned at genesis. Always 50 for founding cohort members." position="top" />
                      </span>
                      <span className={styles.scoreNum} style={{ color: "#8b5cf6" }}>{m.genesis_score ?? 50}</span>
                    </div>
                  </div>

                  <div className={styles.ringRow}>
                    <CountdownRing
                      secondsRemaining={m.seconds_remaining || 0}
                      totalSeconds={GENESIS_TOTAL_SECONDS}
                    />
                    <div className={styles.ringDetails}>
                      <div className={styles.ringDetail}>
                        <span className={styles.detailLabel}>
                          Expiry block
                          <InfoTip text="The Algorand block at which this genesis score decays to zero and the member loses the genesis bonus." position="right" />
                        </span>
                        <span className={styles.detailValue}>{m.expiry_block?.toLocaleString() ?? "—"}</span>
                      </div>
                      <div className={styles.ringDetail}>
                        <span className={styles.detailLabel}>
                          Blocks left
                          <InfoTip text="Blocks remaining until expiry. Algorand averages ~3.9s per block." position="right" />
                        </span>
                        <span className={styles.detailValue}>{m.blocks_remaining?.toLocaleString() ?? "—"}</span>
                      </div>
                      <div className={styles.ringDetail}>
                        <span className={styles.detailLabel}>Time left</span>
                        <span className={styles.detailValue} style={{ color: "#8b5cf6" }}>
                          {m.seconds_remaining ? formatDuration(m.seconds_remaining) : "—"}
                        </span>
                      </div>
                    </div>
                  </div>
                </>
              ) : (
                <p className={styles.notConfigured}>
                  {m.error || "Address not configured"}
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      {/* ── Explanation ────────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          How Genesis Scores Work
          <InfoTip text="This explains the genesis mechanism to judges or demo viewers who ask about it." position="right" />
        </h2>
        <div className={styles.explainerCard}>
          {[
            {
              q: "Why do genesis members get a head-start score?",
              a: "Cold-start problem: new agents have zero history, so buyers can't trust them. Genesis gives founding cohort members a temporary reputation bootstrap so the marketplace isn't empty on launch day.",
              tip: "This is a standard mechanism in reputation systems — like credit builders for people with no credit history.",
            },
            {
              q: "Why does it decay?",
              a: "Permanent free reputation would be gameable. Decay forces members to earn real settlement history before the advantage runs out (~30 days).",
              tip: "1,296,000 blocks × 3.9s/block ≈ 29.5 days on Algorand testnet.",
            },
            {
              q: "What happens when it expires?",
              a: "The genesis_score contribution drops to zero. The agent's score is recalculated from real signals only. If they haven't built history, score drops significantly.",
              tip: "This is the demo talking point: the clock is ticking — agents must earn their reputation.",
            },
          ].map(({ q, a, tip }, i) => (
            <div key={i} className={styles.explainerRow}>
              <div className={styles.explainerQ}>
                {q}
                <InfoTip text={tip} position="right" />
              </div>
              <p className={styles.explainerA}>{a}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
