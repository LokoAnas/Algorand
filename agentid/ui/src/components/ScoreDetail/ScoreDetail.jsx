import { useSelector } from "react-redux";
import { useEffect, useState } from "react";
import { selectSellerA } from "../../store/dashboard/dashboard.selectors";
import ScoreNumber from "../ScoreCard/ScoreNumber";
import TierBadge from "../ScoreCard/TierBadge";
import SignalBars from "../ScoreCard/SignalBars";
import StakeDisplay from "../ScoreCard/StakeDisplay";
import AttestationFlags from "../ScoreCard/AttestationFlags";
import SettlementSummary from "../ScoreCard/SettlementSummary";
import LoadingSkeleton from "../shared/LoadingSkeleton/LoadingSkeleton";
import { resolveTier } from "../../utils/tierResolver";
import styles from "./ScoreDetail.module.scss";

// ── Score history sparkline ────────────────────────────────────────────────────

function useScoreHistory(address, score) {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    if (!address) return;
    try {
      const raw = JSON.parse(localStorage.getItem(`agentid_score_${address}`) || "[]");
      setHistory(raw);
    } catch { setHistory([]); }
  }, [address]);

  useEffect(() => {
    if (!address || !score) return;
    const key = `agentid_score_${address}`;
    try {
      const stored = JSON.parse(localStorage.getItem(key) || "[]");
      const last = stored[stored.length - 1];
      if (last && last.s === score) return;
      const next = [...stored, { t: Date.now(), s: score }].slice(-30);
      localStorage.setItem(key, JSON.stringify(next));
      setHistory(next);
    } catch { /* ignore */ }
  }, [score, address]);

  return history;
}

function Sparkline({ data }) {
  if (data.length < 2) return null;
  const W = 140, H = 36;
  const scores = data.map(d => d.s);
  const min = Math.min(...scores);
  const max = Math.max(...scores);
  const range = max - min || 1;

  const pts = data.map((d, i) => {
    const x = (i / (data.length - 1)) * W;
    const y = H - 4 - ((d.s - min) / range) * (H - 8);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");

  const last = data[data.length - 1];
  const lx = W;
  const ly = H - 4 - ((last.s - min) / range) * (H - 8);

  return (
    <div className={styles.sparklineWrap}>
      <span className={styles.sparklineLabel}>Score history</span>
      <svg width={W} height={H} className={styles.sparkline} overflow="visible">
        <polyline points={pts} fill="none" stroke="#10b981" strokeWidth="1.5"
          strokeLinecap="round" strokeLinejoin="round" />
        <circle cx={lx} cy={ly} r="3" fill="#10b981" />
      </svg>
      <span className={styles.sparklineCount}>{data.length} pts</span>
    </div>
  );
}

const SELLER_A_ADDRESS = import.meta.env.VITE_SELLER_A_ADDRESS || "";

// ── Bottom partner chip row ───────────────────────────────────────────────────

function PartnerChipRow({ euroAttested, microAlgoStaked, apy, sandboxCertified, scenariosPassed, tier, tierColour }) {
  const stakeAlgo = Math.round(microAlgoStaked / 1_000_000);
  const apyDisplay = (apy ?? 4.5).toFixed(1);
  const chips = [];

  if (euroAttested) {
    chips.push(
      <span key="euro" className={styles.chipEuro}>
        🟡 EURO Regulated · Quantos
      </span>
    );
  }

  if (stakeAlgo > 0) {
    chips.push(
      <span key="stake" className={styles.chipStake}>
        🟢 {stakeAlgo} ALGO · Folks Finance · {apyDisplay}% APY
      </span>
    );
  }

  if (sandboxCertified) {
    chips.push(
      <span key="sandbox" className={styles.chipSandbox}>
        ✅ Sandbox {scenariosPassed}/3
      </span>
    );
  }

  if (tier) {
    chips.push(
      <span key="tier" className={styles.chipTier} style={{ borderColor: `${tierColour}60`, color: tierColour }}>
        🏆 {tier}
      </span>
    );
  }

  if (!chips.length) return null;

  return (
    <div className={styles.partnerRow}>
      {chips}
    </div>
  );
}

// ── Main component ────────────────────────────────────────────────────────────

export default function ScoreDetail() {
  const data = useSelector(selectSellerA);

  const score = data?.score ?? 0;
  const history = useScoreHistory(SELLER_A_ADDRESS, score);

  if (!data) return <LoadingSkeleton />;

  const tierInfo     = resolveTier(score);
  const stake        = data.stake ?? {};
  const attestations = data.attestations ?? {};
  const signals      = data.signals ?? {};
  const microAlgo    = stake?.algo_staked ?? stake?.algo_amount ?? 0;

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <div className={styles.agentLabel}>Seller-A</div>
          {SELLER_A_ADDRESS && (
            <div className={styles.address}>
              {SELLER_A_ADDRESS.slice(0, 8)}…{SELLER_A_ADDRESS.slice(-6)}
            </div>
          )}
        </div>
        <div className={styles.scoreCol}>
          <ScoreNumber score={score} />
          <Sparkline data={history} />
        </div>
      </div>

      <TierBadge tier={tierInfo.name} colour={tierInfo.colour} feeRate={tierInfo.feeRate} />

      <div className={styles.section}>
        <SignalBars signals={signals} />
      </div>

      <div className={styles.section}>
        <StakeDisplay stake={stake} xalgoYieldRate={stake?.yield_rate_pct ?? 4.5} />
      </div>

      <div className={styles.section}>
        <AttestationFlags attestations={attestations} />
      </div>

      <div className={styles.section}>
        <SettlementSummary
          settlementCount={data.settlement_count ?? 0}
          disputeCount={data.dispute_count ?? 0}
          usdc={data.usdc_settlement_count ?? 0}
          euro={data.euro_settlement_count ?? 0}
        />
      </div>

      {/* Partner chip row — readable at a glance from across the table */}
      <PartnerChipRow
        euroAttested={attestations?.euro_attested ?? false}
        microAlgoStaked={microAlgo}
        apy={stake?.yield_rate_pct ?? 4.5}
        sandboxCertified={attestations?.sandbox_certified ?? false}
        scenariosPassed={attestations?.scenarios_passed ?? 0}
        tier={tierInfo.name}
        tierColour={tierInfo.colour}
      />
    </div>
  );
}
