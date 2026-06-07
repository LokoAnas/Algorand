import styles from "./EventRow.module.scss";
import { formatAddress } from "../../utils/formatters";

const EVENT_COLOURS = {
  USDC:    "#3b82f6",
  EURO:    "#14b8a6",
  DISPUTE: "#ef4444",
  STAKE:   "#f59e0b",
  DEFAULT: "#6b7280",
};

export default function EventRow({ event }) {
  const { type = "DEFAULT", address = "", scoreDelta = 0, timestamp } = event;
  const colour = EVENT_COLOURS[type] ?? EVENT_COLOURS.DEFAULT;
  const delta  = scoreDelta > 0 ? `+${scoreDelta.toFixed(1)}` : scoreDelta !== 0 ? scoreDelta.toFixed(1) : "";

  return (
    <div className={styles.root}>
      <div className={styles.chip} style={{ background: `${colour}20`, color: colour }}>
        {type}
      </div>
      <span className={styles.addr}>{formatAddress(address, 4)}</span>
      {delta && (
        <span className={styles.delta} style={{ color: scoreDelta >= 0 ? "#10b981" : "#ef4444" }}>
          {delta}
        </span>
      )}
    </div>
  );
}
