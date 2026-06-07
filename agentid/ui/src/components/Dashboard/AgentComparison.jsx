import { useSelector } from "react-redux";
import { useRef, useEffect, useState } from "react";
import { selectSellerA, selectSellerB } from "../../store/dashboard/dashboard.selectors";
import ScoreNumber from "../ScoreCard/ScoreNumber";
import TierBadge from "../ScoreCard/TierBadge";
import SignalBars from "../ScoreCard/SignalBars";
import StakeDisplay from "../ScoreCard/StakeDisplay";
import AttestationFlags from "../ScoreCard/AttestationFlags";
import SettlementSummary from "../ScoreCard/SettlementSummary";
import { resolveTier } from "../../utils/tierResolver";
import { ArrowRight } from "lucide-react";
import styles from "./AgentComparison.module.scss";

export default function AgentComparison() {
  const sellerA = useSelector(selectSellerA);
  const sellerB = useSelector(selectSellerB);

  const chosen = (() => {
    if (!sellerA && !sellerB) return null;
    if (!sellerA) return "B";
    if (!sellerB) return "A";
    return (sellerA.score ?? 0) >= (sellerB.score ?? 0) ? "A" : "B";
  })();

  return (
    <div className={styles.root}>
      <AgentPanel data={sellerA} label="Seller-A" chosen={chosen === "A"} />

      <div className={styles.protocol}>
        <div className={styles.arrow}>
          <ArrowRight size={20} />
        </div>
        <span className={styles.protocolLabel}>Protocol chose</span>
      </div>

      <AgentPanel data={sellerB} label="Seller-B" chosen={chosen === "B"} />
    </div>
  );
}

function AgentPanel({ data, label, chosen }) {
  const score    = data?.score ?? 0;
  const tierInfo = resolveTier(score);
  const stake    = data?.stake ?? {};
  const attestations = data?.attestations ?? {};
  const signals  = data?.signals ?? {};

  // Track score changes for attack/recovery animation
  const prevScore   = useRef(score);
  const [attack, setAttack]   = useState(false); // red flash on score drop
  const [scoring, setScoring] = useState(false); // green flash on score rise
  const attackTimer  = useRef(null);
  const scoringTimer = useRef(null);

  useEffect(() => {
    const prev = prevScore.current;
    prevScore.current = score;
    const delta = score - prev;
    if (delta <= -2 && prev !== score) {
      setAttack(true);
      clearTimeout(attackTimer.current);
      attackTimer.current = setTimeout(() => setAttack(false), 1800);
    } else if (delta >= 1 && prev !== score) {
      setScoring(true);
      clearTimeout(scoringTimer.current);
      scoringTimer.current = setTimeout(() => setScoring(false), 1400);
    }
    return () => {
      clearTimeout(attackTimer.current);
      clearTimeout(scoringTimer.current);
    };
  }, [score]);

  const panelClass = [
    styles.panel,
    chosen    ? styles.chosen   : styles.unchosen,
    attack    ? styles.attacked : "",
    scoring   ? styles.scoring  : "",
  ].filter(Boolean).join(" ");

  return (
    <div
      className={panelClass}
      style={chosen && !attack ? { borderColor: `${tierInfo.colour}60` } : undefined}
    >
      <div className={styles.panelHeader}>
        <span className={styles.label}>{label}</span>
        {chosen && !attack && <span className={styles.chosenBadge}>Protocol chose ✓</span>}
        {attack  && <span className={styles.attackBadge}>▼ DECLINING</span>}
      </div>

      {/* Tier name in large text — readable from across the room */}
      <div className={styles.tierName} style={{ color: attack ? "#ef4444" : tierInfo.colour }}>
        {attack ? "PENALIZED" : tierInfo.name.toUpperCase()}
      </div>

      <ScoreNumber score={score} />
      <TierBadge tier={tierInfo.name} colour={tierInfo.colour} feeRate={tierInfo.feeRate} />

      <div className={styles.mini}>
        <SignalBars signals={signals} />
        <StakeDisplay stake={stake} />
        <AttestationFlags attestations={attestations} />
        <SettlementSummary
          settlementCount={data?.settlement_count ?? 0}
          disputeCount={data?.dispute_count ?? 0}
        />
      </div>
    </div>
  );
}
