import { Shield, Star, CheckCircle, Award, Zap } from "lucide-react";
import { formatFeeRate } from "../../utils/formatters";
import styles from "./TierBadge.module.scss";

const TIER_ICONS = {
  Scout:    Shield,
  Reliable: Star,
  Trusted:  CheckCircle,
  Verified: Award,
  Elite:    Zap,
};

export default function TierBadge({ tier = "Scout", colour = "#9ca3af", feeRate = 0.003 }) {
  const Icon = TIER_ICONS[tier] || Shield;

  return (
    <div className={styles.root}>
      <div className={styles.badge} style={{ color: colour, borderColor: `${colour}40`, background: `${colour}14` }}>
        <Icon size={14} strokeWidth={2.5} />
        <span className={styles.name}>{tier}</span>
      </div>
      <span className={styles.fee} style={{ color: colour }}>
        {formatFeeRate(feeRate)} fee
      </span>
    </div>
  );
}
