import { ExternalLink } from "lucide-react";
import { accountUrl } from "../../../utils/explorerUrl";
import styles from "./ExplorerLink.module.scss";

export default function ExplorerLink({ address, txid }) {
  const url  = txid ? `https://lora.algokit.io/testnet/transaction/${txid}` : accountUrl(address);
  const text = txid ? "View tx on Lora" : "View on Lora";

  return (
    <a href={url} target="_blank" rel="noopener noreferrer" className={styles.link}>
      {text}
      <ExternalLink size={12} />
    </a>
  );
}
