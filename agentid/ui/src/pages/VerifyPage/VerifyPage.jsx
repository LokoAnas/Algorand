import { useState, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./VerifyPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

function truncate(addr) {
  if (!addr) return "Not configured";
  return `${addr.slice(0, 8)}…${addr.slice(-6)}`;
}

function ScoreRangeBar({ score, min, max }) {
  if (score === null) return null;
  const pct = (score / 100) * 100;
  const minPct = min;
  const maxPct = max;
  const pass = score >= min && score <= max;
  return (
    <div className={styles.rangeBar}>
      <div className={styles.rangeTrack}>
        <div
          className={styles.rangeZone}
          style={{ left: `${minPct}%`, width: `${maxPct - minPct}%` }}
        />
        <div
          className={`${styles.rangeDot} ${pass ? styles.rangeDotPass : styles.rangeDotFail}`}
          style={{ left: `${pct}%` }}
        />
      </div>
      <div className={styles.rangeLabels}>
        <span>0</span>
        <span>50</span>
        <span>100</span>
      </div>
    </div>
  );
}

export default function VerifyPage() {
  const [results, setResults]   = useState([]);
  const [allPass, setAllPass]   = useState(null);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);
  const [lastRun, setLastRun]   = useState(null);

  const runVerify = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/verify`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const d = await res.json();
      setResults(d.results || []);
      setAllPass(d.all_pass ?? null);
      setLastRun(new Date().toLocaleTimeString());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>
            Score Verifier
            <InfoTip text="Queries the live AgentID contract for each demo agent and checks whether their score falls within the expected range. All agents must PASS before the demo looks correct." position="bottom" />
          </h1>
          <p className={styles.subtitle}>
            Checks actual on-chain scores against expected demo ranges
          </p>
        </div>
        <div className={styles.headerRight}>
          {lastRun && (
            <span className={styles.lastRun}>Last run: {lastRun}</span>
          )}
          <button
            className={`${styles.verifyBtn} ${loading ? styles.verifyBtnLoading : ""}`}
            onClick={runVerify}
            disabled={loading}
          >
            {loading ? "Verifying…" : "▶ Run Verify"}
          </button>
        </div>
      </div>

      {allPass !== null && (
        <div className={`${styles.summaryBanner} ${allPass ? styles.bannerPass : styles.bannerFail}`}>
          {allPass
            ? "✓ All agents within expected score ranges — demo ready"
            : "✗ One or more agents outside expected range — check below"}
        </div>
      )}

      {error && (
        <div className={styles.errorBanner}>⚠ {error}</div>
      )}

      {results.length === 0 && !loading && !error && (
        <div className={styles.emptyState}>
          <p>Click "Run Verify" to check all demo agent scores.</p>
        </div>
      )}

      {results.length > 0 && (
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Agent</th>
                <th>Address</th>
                <th>Score</th>
                <th>Expected <InfoTip text="Score range set by seed scripts. Actual score must land inside this range for the demo to work correctly." position="top" /></th>
                <th>Tier</th>
                <th>Settlements</th>
                <th>Disputes</th>
                <th>Stake <InfoTip text="ALGO staked via Folks Finance. Only Seller-A should have a non-zero stake." position="top" /></th>
                <th>EURO <InfoTip text="EURO attestation flag. Set by deployer wallet after verifying the agent holds Quantos EURO stablecoin. Needed for elite score." position="top" /></th>
                <th>Sandbox <InfoTip text="Set after all 3 sandbox scenarios pass. Required for the sandbox certification signal." position="top" /></th>
                <th>Status <InfoTip text="PASS = score within expected range. FAIL = outside range, re-seed needed. ERROR = contract unreachable." position="top" /></th>
              </tr>
            </thead>
            <tbody>
              {results.map(r => (
                <tr key={r.key} className={r.pass ? styles.rowPass : styles.rowFail}>
                  <td><span className={styles.agentLabel}>{r.label}</span></td>
                  <td>
                    <span className={styles.mono}>
                      {r.address
                        ? <a href={`https://lora.algokit.io/testnet/account/${r.address}`} target="_blank" rel="noopener noreferrer" className={styles.addrLink}>{truncate(r.address)}</a>
                        : <em className={styles.notConfigured}>not set</em>
                      }
                    </span>
                  </td>
                  <td>
                    {r.score !== null
                      ? <span className={styles.scoreNum}>{r.score}</span>
                      : <span className={styles.na}>—</span>
                    }
                    {r.score !== null && (
                      <ScoreRangeBar score={r.score} min={r.expected_min} max={r.expected_max} />
                    )}
                  </td>
                  <td>
                    <span className={styles.range}>{r.expected_min}–{r.expected_max}</span>
                  </td>
                  <td>
                    {r.tier
                      ? <span className={styles.tier}>{r.tier}</span>
                      : <span className={styles.na}>—</span>
                    }
                  </td>
                  <td className={styles.num}>{r.settlement_count}</td>
                  <td className={`${styles.num} ${r.dispute_count > 0 ? styles.red : ""}`}>{r.dispute_count}</td>
                  <td className={styles.num}>{r.stake_algo > 0 ? `${r.stake_algo.toFixed(0)} ◎` : "—"}</td>
                  <td>{r.euro_attested      ? <span className={styles.checkYes}>✓</span> : <span className={styles.checkNo}>✗</span>}</td>
                  <td>{r.sandbox_certified  ? <span className={styles.checkYes}>✓</span> : <span className={styles.checkNo}>✗</span>}</td>
                  <td>
                    {r.error
                      ? <span className={styles.statusError} title={r.error}>ERROR</span>
                      : r.pass
                        ? <span className={styles.statusPass}>PASS</span>
                        : <span className={styles.statusFail}>FAIL</span>
                    }
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
