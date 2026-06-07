import { Link } from "react-router-dom";
import styles from "./NotFoundPage.module.scss";

export default function NotFoundPage() {
  return (
    <div className={styles.root}>
      <h1 className={styles.code}>404</h1>
      <p className={styles.msg}>Page not found</p>
      <Link to="/" className={styles.link}>Go to dashboard</Link>
    </div>
  );
}
