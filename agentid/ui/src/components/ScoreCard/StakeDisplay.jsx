import styles from "./StakeDisplay.module.scss";

export default function StakeDisplay({ stake = {}, xalgoYieldRate = 4.5 }) {
  const microAlgo = stake?.algo_staked ?? stake?.algo_amount ?? 0;
  const xalgo     = stake?.xalgo_balance ?? 0;
  const apy       = xalgoYieldRate ?? 4.5;

  if (!microAlgo) {
    return (
      <div className={styles.root}>
        <div className={styles.emptyRow}>
          <span className={styles.label}>Builder stake</span>
          <span className={styles.none}>No stake</span>
        </div>
      </div>
    );
  }

  const stakeAlgo    = (microAlgo / 1_000_000).toFixed(0);
  const xalgoDisplay = xalgo > 0 ? (xalgo / 1_000_000).toFixed(4) : null;
  const yearlyYield  = ((microAlgo / 1_000_000) * apy / 100).toFixed(2);

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <span className={styles.label}>Builder Stake</span>
        <span className={styles.folksChip}>Folks Finance</span>
      </div>

      <div className={styles.positionRow}>
        <div className={styles.amountBlock}>
          <span className={styles.algoNum}>{stakeAlgo}</span>
          <span className={styles.algoUnit}>ALGO</span>
        </div>
        <span className={styles.arrow}>→</span>
        <div className={styles.xalgoBlock}>
          {xalgoDisplay && <span className={styles.xalgoNum}>{xalgoDisplay}</span>}
          <span className={styles.xalgoUnit}>xALGO</span>
          <span className={styles.xalgoSub}>position</span>
        </div>
      </div>

      <div className={styles.apyPill}>
        <span className={styles.apyDot} />
        earning ~{apy.toFixed(1)}% APY · {yearlyYield} ALGO / yr
      </div>

      <div className={styles.slashNote}>
        ⚡ Slashable on upheld dispute · remainder keeps earning
      </div>
    </div>
  );
}
