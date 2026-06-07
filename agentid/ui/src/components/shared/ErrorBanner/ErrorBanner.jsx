import styles from "./ErrorBanner.module.scss";

export default function ErrorBanner({ message, onRetry }) {
  const display = message || "Failed to load agent data";

  return (
    <div className={styles.root}>
      <span className={styles.icon}>⚠</span>
      <span className={styles.message}>{display}</span>
      {onRetry && (
        <button className={styles.retry} onClick={onRetry}>Retry</button>
      )}
    </div>
  );
}
