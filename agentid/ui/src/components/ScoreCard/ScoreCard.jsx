import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchScoreRequest } from "../../store/score/score.actions";
import { selectScore, selectScoreLoading, selectScoreError, selectTierInfo } from "../../store/score/score.selectors";
import ScoreNumber from "./ScoreNumber";
import TierBadge from "./TierBadge";
import SignalBars from "./SignalBars";
import StakeDisplay from "./StakeDisplay";
import AttestationFlags from "./AttestationFlags";
import SettlementSummary from "./SettlementSummary";
import LoadingSkeleton from "../shared/LoadingSkeleton/LoadingSkeleton";
import ErrorBanner from "../shared/ErrorBanner/ErrorBanner";
import ExplorerLink from "../shared/ExplorerLink/ExplorerLink";
import styles from "./ScoreCard.module.scss";

export default function ScoreCard({ agentAddress, compact = false }) {
  const dispatch = useDispatch();
  const data     = useSelector(selectScore);
  const loading  = useSelector(selectScoreLoading);
  const error    = useSelector(selectScoreError);
  const tierInfo = useSelector(selectTierInfo);

  useEffect(() => {
    if (agentAddress) dispatch(fetchScoreRequest(agentAddress));
  }, [agentAddress]);

  if (loading) return <LoadingSkeleton />;
  if (error)   return <ErrorBanner message={error} />;
  if (!data)   return null;

  const { score, stake, attestations, settlement_count, dispute_count, signals = {}, caution } = data;
  const tier    = tierInfo ?? { name: "Scout", colour: "#9ca3af", feeRate: 0.003 };
  const usdc    = data.usdc_settlement_count ?? 0;
  const euro    = data.euro_settlement_count ?? 0;

  return (
    <div
      className={`${styles.card} ${tier.name === "Elite" ? styles.elite : ""}`}
      style={tier.name === "Elite" ? { boxShadow: "0 0 48px rgba(245,158,11,0.15)" } : {}}
    >
      {caution && (
        <div className={styles.caution}>⚠ Caution: score below 20</div>
      )}

      <ScoreNumber score={score} />
      <TierBadge tier={tier.name} colour={tier.colour} feeRate={tier.feeRate} />

      {!compact && (
        <>
          <SignalBars signals={signals} />
          <StakeDisplay stake={stake} />
          <AttestationFlags attestations={attestations} />
          <SettlementSummary
            settlementCount={settlement_count}
            disputeCount={dispute_count}
            usdc={usdc}
            euro={euro}
          />
          {agentAddress && (
            <div className={styles.footer}>
              <ExplorerLink address={agentAddress} />
            </div>
          )}
        </>
      )}
    </div>
  );
}
