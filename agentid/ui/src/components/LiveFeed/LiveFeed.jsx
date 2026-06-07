import { useSelector } from "react-redux";
import { selectLiveEvents } from "../../store/dashboard/dashboard.selectors";
import EventRow from "./EventRow";
import styles from "./LiveFeed.module.scss";

export default function LiveFeed() {
  const events = useSelector(selectLiveEvents);

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <h3 className={styles.title}>Live Feed</h3>
        <span className={styles.dot} />
      </div>
      <div className={styles.list}>
        {events.length === 0 ? (
          <p className={styles.empty}>Waiting for on-chain events...</p>
        ) : (
          events.map((evt, i) => <EventRow key={i} event={evt} />)
        )}
      </div>
    </div>
  );
}
