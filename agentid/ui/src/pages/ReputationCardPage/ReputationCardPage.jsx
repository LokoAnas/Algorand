import { useState } from "react";
import { useDispatch } from "react-redux";
import { fetchScoreRequest, clearScore } from "../../store/score/score.actions";
import AddressInput from "../../components/shared/AddressInput/AddressInput";
import ScoreCard from "../../components/ScoreCard/ScoreCard";
import NetworkBadge from "../../components/shared/NetworkBadge/NetworkBadge";
import styles from "./ReputationCardPage.module.scss";

export default function ReputationCardPage() {
  const dispatch = useDispatch();
  const [address, setAddress] = useState(null);

  function handleSubmit(addr) {
    setAddress(addr);
    dispatch(fetchScoreRequest(addr));
  }

  function handleClear() {
    setAddress(null);
    dispatch(clearScore());
  }

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>AgentID</h1>
          <span className={styles.subtitle}>Reputation Lookup</span>
        </div>
        <NetworkBadge />
      </header>

      <div className={styles.content}>
        <div className={styles.inputSection}>
          <p className={styles.desc}>
            Enter any Algorand agent address to view its trust score, tier, signal breakdown,
            and on-chain reputation history.
          </p>
          <AddressInput
            onSubmit={handleSubmit}
            placeholder="SELLER1A2B3C4D5E... (58 characters)"
          />
          {address && (
            <button className={styles.clear} onClick={handleClear}>Clear</button>
          )}
        </div>

        {address && (
          <div className={styles.cardWrapper}>
            <ScoreCard agentAddress={address} />
          </div>
        )}
      </div>
    </div>
  );
}
