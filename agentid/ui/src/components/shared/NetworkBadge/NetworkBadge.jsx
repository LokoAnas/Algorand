import { useSelector } from "react-redux";
import { selectNetwork } from "../../../store/ui/ui.selectors";
import styles from "./NetworkBadge.module.scss";

export default function NetworkBadge() {
  const network = useSelector(selectNetwork);
  const isTest  = network === "testnet";

  return (
    <span className={`${styles.badge} ${isTest ? styles.testnet : styles.mainnet}`}>
      {network === "testnet" ? "TestNet" : "MainNet"}
    </span>
  );
}
