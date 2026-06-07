import { useSelector, useDispatch } from "react-redux";
import { selectPaymentMode } from "../../../store/ui/ui.selectors";
import { setPaymentMode } from "../../../store/ui/ui.actions";
import InfoTip from "../InfoTip/InfoTip";
import styles from "./PaymentModeSelector.module.scss";

const MODES = [
  {
    key:     "usdc",
    label:   "USDC",
    network: "Testnet",
    tip:     "Pay with Circle USDC on Algorand Testnet. Default mode. Uses GoPlausible facilitator.",
  },
  {
    key:     "eurd",
    label:   "EURD",
    network: "Mainnet",
    tip:     "Pay with Quantoz EURD — MiCA-regulated euro token on Algorand Mainnet. Requires Quantoz wallet. Mainnet only.",
  },
];

export default function PaymentModeSelector() {
  const dispatch = useDispatch();
  const mode     = useSelector(selectPaymentMode);

  return (
    <div className={styles.root}>
      <span className={styles.label}>Payment</span>
      <div className={styles.toggle}>
        {MODES.map(m => (
          <button
            key={m.key}
            className={`${styles.chip} ${mode === m.key ? styles.chipActive : ""} ${m.key === "eurd" ? styles.chipEurd : styles.chipUsdc}`}
            onClick={() => dispatch(setPaymentMode(m.key))}
            title={m.tip}
          >
            <span className={styles.chipLabel}>{m.label}</span>
            <span className={`${styles.chipNet} ${m.key === "eurd" ? styles.chipNetMainnet : styles.chipNetTestnet}`}>
              {m.network}
            </span>
          </button>
        ))}
      </div>
      <InfoTip
        text="Switch payment currency for x402 trust queries. USDC runs on Algorand Testnet. EURD (Quantoz) runs on Algorand Mainnet — requires a Quantoz-provisioned wallet address."
        position="bottom"
      />
    </div>
  );
}
