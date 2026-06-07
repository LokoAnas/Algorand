import { useEffect, useRef, useState, useCallback } from "react";
import styles from "./ScoreNumber.module.scss";

const SCORE_COLOURS = [
  { min: 0,   colour: "#ef4444" }, // red
  { min: 40,  colour: "#f59e0b" }, // amber
  { min: 65,  colour: "#10b981" }, // emerald
  { min: 80,  colour: "#3b82f6" }, // blue
  { min: 95,  colour: "#f59e0b" }, // gold (elite)
];

function scoreColour(score) {
  for (let i = SCORE_COLOURS.length - 1; i >= 0; i--) {
    if (score >= SCORE_COLOURS[i].min) return SCORE_COLOURS[i].colour;
  }
  return SCORE_COLOURS[0].colour;
}

export default function ScoreNumber({ score = 0, animated = true }) {
  const [displayed, setDisplayed] = useState(0);
  const [delta, setDelta]         = useState(0);
  const [flash, setFlash]         = useState(null); // "up" | "down" | null
  const frameRef     = useRef(null);
  const prevScore    = useRef(score);
  const flashTimer   = useRef(null);

  useEffect(() => {
    const prev = prevScore.current;
    prevScore.current = score;

    // Detect meaningful change (ignore initial mount where prev===score)
    const d = score - prev;
    if (Math.abs(d) >= 0.5 && prev !== score) {
      setDelta(d);
      setFlash(d > 0 ? "up" : "down");
      clearTimeout(flashTimer.current);
      flashTimer.current = setTimeout(() => setFlash(null), 1600);
    }

    if (!animated) { setDisplayed(score); return; }
    const target  = Math.round(score);
    const start   = displayed;
    const duration = 800;
    const startTime = performance.now();

    function step(now) {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplayed(Math.round(start + (target - start) * eased));
      if (progress < 1) frameRef.current = requestAnimationFrame(step);
    }

    frameRef.current = requestAnimationFrame(step);
    return () => {
      cancelAnimationFrame(frameRef.current);
      clearTimeout(flashTimer.current);
    };
  }, [score]);

  const colour = scoreColour(displayed);
  const ringClass = [
    styles.ring,
    flash === "up"   ? styles.flashUp   : "",
    flash === "down" ? styles.flashDown : "",
  ].filter(Boolean).join(" ");

  return (
    <div className={styles.root}>
      <div
        className={ringClass}
        style={{ borderColor: colour, boxShadow: `0 0 32px ${colour}40` }}
      >
        <span className={styles.number} style={{ color: colour }}>
          {displayed}
        </span>
        <span className={styles.max}>/100</span>
      </div>
      {flash && (
        <div className={`${styles.deltaBadge} ${flash === "up" ? styles.deltaUp : styles.deltaDown}`}>
          {delta > 0 ? "+" : ""}{delta.toFixed(1)} {delta > 0 ? "↑" : "↓"}
        </div>
      )}
    </div>
  );
}
