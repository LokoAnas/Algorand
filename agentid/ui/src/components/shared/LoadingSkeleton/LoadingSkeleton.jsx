import styles from "./LoadingSkeleton.module.scss";

export default function LoadingSkeleton() {
  return (
    <div className={styles.root}>
      <div className={`${styles.circle} ${styles.shimmer}`} />
      <div className={`${styles.line} ${styles.short} ${styles.shimmer}`} />
      {[60, 80, 45, 70, 55].map((w, i) => (
        <div key={i} className={styles.signalRow}>
          <div className={`${styles.label} ${styles.shimmer}`} />
          <div className={`${styles.bar} ${styles.shimmer}`} style={{ width: `${w}%` }} />
        </div>
      ))}
    </div>
  );
}
