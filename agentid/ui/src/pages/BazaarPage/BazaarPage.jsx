import { useState, useEffect, useCallback } from "react";
import { useSelector } from "react-redux";
import { selectPaymentMode } from "../../store/ui/ui.selectors";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./BazaarPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

export default function BazaarPage() {
  const paymentMode = useSelector(selectPaymentMode);
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);

  const fetchBazaar = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/.well-known/x402`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setData(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchBazaar(); }, [fetchBazaar]);

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Bazaar Discovery</h1>
          <p className={styles.subtitle}>
            Live render of the <code className={styles.code}>/.well-known/x402</code> service manifest.
          </p>
        </div>
        <div className={styles.headerRight}>
          <InfoTip
            text="Any x402-compatible AI agent can GET this URL to auto-discover available services, pricing, and the AgentID trust contract. This is the standard x402 discovery mechanism."
            position="bottom"
          />
          <button className={styles.refreshBtn} onClick={fetchBazaar} disabled={loading}>
            {loading ? "Loading…" : "↻ Refresh"}
          </button>
        </div>
      </div>

      <div className={styles.urlBar}>
        <span className={styles.urlMethod}>GET</span>
        <span className={styles.urlPath}>{MW}/.well-known/x402</span>
        <InfoTip
          text="This is the standardized path that x402-compatible agents check for service discovery. It's analogous to robots.txt for AI agents."
          position="bottom"
        />
      </div>

      {error && <div className={styles.errorBanner}>⚠ {error}</div>}

      {data && (
        <>
          {/* ── Human summary ────────────────────────────────────────────── */}
          <div className={styles.summaryCard}>
            <div className={styles.summaryRow}>
              <span className={styles.summaryLabel}>
                Service
                <InfoTip text="Human-readable service name returned in the manifest." position="right" />
              </span>
              <span className={styles.summaryValue}>{data.name || data.service || "—"}</span>
            </div>
            {data.description && (
              <div className={styles.summaryRow}>
                <span className={styles.summaryLabel}>Description</span>
                <span className={styles.summaryValue}>{data.description}</span>
              </div>
            )}
            {data.contract_app_id !== undefined && (
              <div className={styles.summaryRow}>
                <span className={styles.summaryLabel}>
                  Contract App ID
                  <InfoTip text="The deployed AgentID smart contract ID. Buyers can use this to independently verify trust scores on-chain." position="right" />
                </span>
                <span className={`${styles.summaryValue} ${styles.mono}`}>{data.contract_app_id}</span>
              </div>
            )}
            {data.network && (
              <div className={styles.summaryRow}>
                <span className={styles.summaryLabel}>Network</span>
                <span className={styles.summaryValue}>{data.network}</span>
              </div>
            )}
          </div>

          {/* ── Payment modes panel ───────────────────────────────────────── */}
          {data.payment_modes && (
            <section className={styles.section}>
              <h2 className={styles.sectionTitle}>
                Payment Modes
                <InfoTip text="Two accepted payment currencies. USDC runs on Algorand Testnet. EURD (Quantoz) runs on Algorand Mainnet — no testnet support. Toggle in the nav bar." position="right" />
              </h2>
              <div className={styles.modeGrid}>
                {Object.entries(data.payment_modes).map(([key, pm]) => {
                  const isActive = paymentMode === key;
                  const isEurd   = key === "eurd";
                  return (
                    <div
                      key={key}
                      className={`${styles.modeCard} ${isActive ? styles.modeCardActive : ""} ${isEurd ? styles.modeCardEurd : styles.modeCardUsdc}`}
                    >
                      <div className={styles.modeCardTop}>
                        <span className={styles.modeAsset}>{pm.asset}</span>
                        <span className={`${styles.modeNetBadge} ${isEurd ? styles.modeNetMainnet : styles.modeNetTestnet}`}>
                          {pm.network_label || pm.network}
                        </span>
                        {isActive && <span className={styles.modeActivePill}>Active</span>}
                      </div>
                      <div className={styles.modeCardBody}>
                        <div className={styles.modeStat}>
                          <span className={styles.modeStatLabel}>Price</span>
                          <span className={styles.modeStatValue}>{pm.price}</span>
                        </div>
                        <div className={styles.modeStat}>
                          <span className={styles.modeStatLabel}>ASA ID</span>
                          <span className={`${styles.modeStatValue} ${styles.mono}`}>{pm.asset_id || "—"}</span>
                        </div>
                        <div className={styles.modeStat}>
                          <span className={styles.modeStatLabel}>Decimals</span>
                          <span className={styles.modeStatValue}>{pm.decimals}</span>
                        </div>
                        <div className={styles.modeStat}>
                          <span className={styles.modeStatLabel}>Endpoint</span>
                          <span className={`${styles.modeStatValue} ${styles.mono}`}>{pm.endpoint}</span>
                        </div>
                        <div className={styles.modeStat}>
                          <span className={styles.modeStatLabel}>Status</span>
                          <span className={`${styles.modeReady} ${pm.ready ? styles.modeReadyOk : styles.modeReadyWarn}`}>
                            {pm.ready ? "✓ Ready" : isEurd ? "⚠ Needs QUANTOZ_ADDRESS" : "⚠ Needs AVM_ADDRESS"}
                          </span>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* ── Resources / routes ────────────────────────────────────────── */}
          {data.resources && data.resources.length > 0 && (
            <section className={styles.section}>
              <h2 className={styles.sectionTitle}>
                Protected Routes
                <InfoTip text="These endpoints require an x402 micro-payment before the full response is returned." position="right" />
              </h2>
              <div className={styles.routeList}>
                {data.resources.map((r, i) => {
                  const isEurdRoute = r.asset === "EURD";
                  const isActive    = (paymentMode === "eurd") === isEurdRoute;
                  return (
                    <div key={i} className={`${styles.routeCard} ${isActive ? styles.routeCardActive : ""} ${isEurdRoute ? styles.routeCardEurd : ""}`}>
                      <div className={styles.routeTop}>
                        <span className={styles.routeMethod}>{r.method || "GET"}</span>
                        <span className={styles.routePath}>{r.path || r.url}</span>
                        <span className={`${styles.routeNetBadge} ${isEurdRoute ? styles.routeNetMainnet : styles.routeNetTestnet}`}>
                          {isEurdRoute ? "Mainnet" : "Testnet"}
                        </span>
                        {isActive && <span className={styles.routeActivePill}>Active mode</span>}
                        <InfoTip
                          text={r.description || `Costs ${r.price} ${r.asset || "USDC"} per request.`}
                          position="left"
                        />
                      </div>
                      {r.price !== undefined && (
                        <div className={styles.routeMeta}>
                          <span className={`${styles.priceBadge} ${isEurdRoute ? styles.priceBadgeEurd : ""}`}>
                            {r.price} {r.asset || "USDC"}
                          </span>
                          {!r.configured && isEurdRoute && (
                            <span className={styles.routeWarn}>⚠ QUANTOZ_ADDRESS not set</span>
                          )}
                          {r.note && <span className={styles.routeNote}>{r.note}</span>}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* ── Raw JSON ──────────────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              Raw Manifest
              <InfoTip text="The exact JSON an x402 agent receives when it calls /.well-known/x402. Agents parse this to configure their payment client automatically." position="right" />
            </h2>
            <pre className={styles.rawJson}>{JSON.stringify(data, null, 2)}</pre>
          </section>
        </>
      )}
    </div>
  );
}
