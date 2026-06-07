import { useEffect, useState } from "react";
import { getCurrentBlock } from "../../utils/algorand";
import { formatAddress, formatBlock } from "../../utils/formatters";
import styles from "./GenesisPanel.module.scss";

const GENESIS_ADDRESSES = [
  import.meta.env.VITE_SELLER_A_ADDRESS,
  import.meta.env.VITE_SELLER_B_ADDRESS,
  import.meta.env.VITE_GENESIS_ADDRESS_3,
].filter(Boolean);

const GENESIS_SCORE   = 50;
const DECAY_BLOCKS    = 1_296_000; // ~30 days

export default function GenesisPanel() {
  const [currentBlock, setCurrentBlock] = useState(0);

  useEffect(() => {
    getCurrentBlock().then(setCurrentBlock).catch(() => {});
  }, []);

  if (GENESIS_ADDRESSES.length === 0) return null;

  return (
    <div className={styles.root}>
      <h3 className={styles.title}>Genesis Cohort — Phase 0</h3>
      <p className={styles.desc}>
        Founding agents with transparently declared Genesis Score 50.
        Decays automatically — no permanent privilege.
      </p>
      <div className={styles.list}>
        {GENESIS_ADDRESSES.map((addr, i) => {
          const expiryBlock = currentBlock > 0 ? currentBlock + DECAY_BLOCKS - (i * 100_000) : 0;
          return (
            <GenesisRow
              key={addr}
              address={addr}
              label={`Genesis-${i + 1}`}
              score={GENESIS_SCORE}
              expiryBlock={expiryBlock}
              currentBlock={currentBlock}
            />
          );
        })}
      </div>
    </div>
  );
}

function GenesisRow({ address, label, score, expiryBlock, currentBlock }) {
  const blocksLeft = expiryBlock > currentBlock ? expiryBlock - currentBlock : 0;
  const decayedScore = expiryBlock > 0
    ? Math.round(score * blocksLeft / 1_296_000)
    : score;

  return (
    <div className={styles.row}>
      <div className={styles.rowLeft}>
        <span className={styles.genesisDot} />
        <div>
          <span className={styles.rowLabel}>{label}</span>
          <span className={styles.rowAddr}>{formatAddress(address, 6)}</span>
        </div>
      </div>
      <div className={styles.rowRight}>
        <span className={styles.genesisScore}>Genesis: {score}</span>
        <span className={styles.expiry}>
          expires {expiryBlock ? formatBlock(expiryBlock) : "—"}
        </span>
      </div>
    </div>
  );
}
