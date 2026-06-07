import styles from "./SettlementSummary.module.scss";

export default function SettlementSummary({ settlementCount = 0, disputeCount = 0, usdc = 0, euro = 0 }) {
  const total = usdc + euro || 1;
  const usdcPct = Math.round((usdc / total) * 100);
  const euroPct = Math.round((euro / total) * 100);

  return (
    <div className={styles.root}>
      <div className={styles.row}>
        <Stat label="Settlements" value={settlementCount.toLocaleString()} />
        <Stat label="Disputes" value={disputeCount.toLocaleString()} warn={disputeCount > 0} />
      </div>

      {(usdc > 0 || euro > 0) && (
        <div className={styles.splitSection}>
          <span className={styles.splitLabel}>Currency split</span>
          <div className={styles.bar}>
            {usdc > 0 && (
              <div
                className={styles.barUsdc}
                style={{ width: `${usdcPct}%` }}
                title={`${usdc} USDC settlements`}
              />
            )}
            {euro > 0 && (
              <div
                className={styles.barEuro}
                style={{ width: `${euroPct}%` }}
                title={`${euro} EURO settlements`}
              />
            )}
          </div>
          <div className={styles.legend}>
            {usdc > 0 && (
              <span className={styles.legendUsdc}>
                <span className={styles.legendDot} style={{ background: "#3b82f6" }} />
                {usdc} USDC
              </span>
            )}
            {euro > 0 && (
              <span className={styles.legendEuro}>
                <span className={styles.legendDot} style={{ background: "#f5a623" }} />
                {euro} EURO · Quantos
              </span>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, warn = false }) {
  return (
    <div className={styles.stat}>
      <span className={styles.statValue} style={{ color: warn ? "#ef4444" : undefined }}>{value}</span>
      <span className={styles.statLabel}>{label}</span>
    </div>
  );
}
