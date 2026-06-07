import { useEffect } from "react";
import { useDispatch } from "react-redux";
import { fetchDashboardRequest, startLiveRefresh, stopLiveRefresh } from "../../store/dashboard/dashboard.actions";
import AgentComparison from "./AgentComparison";
import GenesisPanel from "../GenesisPanel/GenesisPanel";
import LiveFeed from "../LiveFeed/LiveFeed";
import NetworkBadge from "../shared/NetworkBadge/NetworkBadge";
import styles from "./Dashboard.module.scss";

export default function Dashboard() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchDashboardRequest());
    dispatch(startLiveRefresh());
    return () => dispatch(stopLiveRefresh());
  }, []);

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.titleRow}>
          <div className={styles.logoBlock}>
            <img src="/basma-logo.svg" alt="BASMA" className={styles.logo} />
            <span className={styles.agentIdLabel}>AgentID</span>
          </div>
          <span className={styles.subtitle}>Proof-of-Excellence Protocol</span>
        </div>
        <NetworkBadge />
      </header>

      <div className={styles.grid}>
        <div className={styles.comparison}>
          <h2 className={styles.sectionTitle}>Live Agent Trust Comparison</h2>
          <AgentComparison />
        </div>

        <div className={styles.side}>
          <GenesisPanel />
          <LiveFeed />
        </div>
      </div>
    </div>
  );
}
