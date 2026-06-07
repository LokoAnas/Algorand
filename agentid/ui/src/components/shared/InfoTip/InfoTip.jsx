import { useState } from "react";
import styles from "./InfoTip.module.scss";

/**
 * Small ⓘ circle that shows a tooltip on hover.
 * position: "top" | "bottom" | "right" | "left"
 */
export default function InfoTip({ text, position = "top" }) {
  const [show, setShow] = useState(false);

  return (
    <span
      className={styles.wrap}
      onMouseEnter={() => setShow(true)}
      onMouseLeave={() => setShow(false)}
      onFocus={() => setShow(true)}
      onBlur={() => setShow(false)}
      tabIndex={0}
      aria-label={text}
    >
      <span className={styles.icon}>ⓘ</span>
      {show && (
        <span className={`${styles.tip} ${styles[position]}`} role="tooltip">
          {text}
        </span>
      )}
    </span>
  );
}
