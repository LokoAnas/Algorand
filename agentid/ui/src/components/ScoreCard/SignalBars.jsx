import InfoTip from "../shared/InfoTip/InfoTip";
import styles from "./SignalBars.module.scss";

const SIGNALS = [
  {
    key: "finality_rate", label: "Settlement Finality Rate", weight: 25, colour: "#10b981",
    tip: "% of payments where seller confirmed delivery before timeout. Drives 25% of score. Grows with every clean settlement — drops when timeouts occur.",
  },
  {
    key: "counterparty_diversity", label: "Counterparty Diversity", weight: 20, colour: "#3b82f6",
    tip: "Unique buyer addresses you've traded with. Concentrated counterparties (few buyers) look suspicious. Drives 20% of score. Improves as you trade with more distinct buyers.",
  },
  {
    key: "time_weighted", label: "Time-Weighted Activity", weight: 20, colour: "#8b5cf6",
    tip: "Recency and consistency of your settlement history. Decays after ~7 days of inactivity. Drives 20% of score. Resets upward with any new settlement.",
  },
  {
    key: "endorsement", label: "Stake-Weighted Endorsement", weight: 20, colour: "#f59e0b",
    tip: "Vouching weight from other staked agents who have endorsed your address. Drives 20% of score. Increases when peers with active xALGO stakes endorse you.",
  },
  {
    key: "dispute_ratio", label: "Dispute Ratio", weight: 10, colour: "#ef4444",
    tip: "disputes ÷ settlements — inverted: low is good. Drives 10% of score. Caution flag set at ratio > 0.15. Accumulated disputes cannot be un-done — settle clean.",
  },
];

export default function SignalBars({ signals = {} }) {
  return (
    <div className={styles.root}>
      <h4 className={styles.title}>Signal Breakdown</h4>
      {SIGNALS.map(({ key, label, weight, colour, tip }) => {
        const raw   = signals[key] ?? 0;
        const value = Math.min(100, Math.max(0, Math.round(raw)));
        return (
          <div key={key} className={styles.signal}>
            <div className={styles.header}>
              <div className={styles.labelRow}>
                <span className={styles.label}>{label}</span>
                <InfoTip text={tip} position="top" />
              </div>
              <div className={styles.right}>
                <span className={styles.weight}>{weight}%</span>
                <span className={styles.value} style={{ color: colour }}>{value}</span>
              </div>
            </div>
            <div className={styles.track}>
              <div
                className={styles.fill}
                style={{ width: `${value}%`, background: colour }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}
