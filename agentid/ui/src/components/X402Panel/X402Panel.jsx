import { useEffect, useRef, useState, useCallback } from "react";
import styles from "./X402Panel.module.scss";

const MIDDLEWARE_URL = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";
const MAX_LINES = 60;

function ts() {
  return new Date().toLocaleTimeString("en-US", { hour12: false });
}

export default function X402Panel() {
  const [lines, setLines]   = useState([]);
  const [btnState, setBtnState] = useState("idle"); // idle | pending | ok | error
  const outputRef = useRef(null);
  const esRef     = useRef(null);

  const addLine = useCallback((line) => {
    setLines(prev => {
      const next = [...prev, { id: `${Date.now()}-${Math.random()}`, line, ts: ts() }];
      return next.length > MAX_LINES ? next.slice(-MAX_LINES) : next;
    });
  }, []);

  // Auto-scroll
  useEffect(() => {
    const el = outputRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [lines]);

  // Subscribe to terminal SSE, show only x402-kind lines
  const connect = useCallback(() => {
    if (esRef.current) esRef.current.close();
    const es = new EventSource(`${MIDDLEWARE_URL}/api/stream/terminal`);
    esRef.current = es;
    es.onmessage = (e) => {
      try {
        const { line, kind } = JSON.parse(e.data);
        if (kind === "x402" && line) addLine(line);
      } catch { /* ignore */ }
    };
    es.onerror = () => {
      es.close();
      esRef.current = null;
      setTimeout(connect, 1500);
    };
  }, [addLine]);

  useEffect(() => {
    connect();
    return () => { if (esRef.current) { esRef.current.close(); esRef.current = null; } };
  }, [connect]);

  const handleTrigger = async () => {
    if (btnState === "pending") return;
    setBtnState("pending");
    addLine("▶ triggering x402 payment…");
    try {
      const res  = await fetch(`${MIDDLEWARE_URL}/api/admin/x402/trigger`, { method: "POST" });
      const data = await res.json();
      if (data.ok) {
        setBtnState("ok");
        setTimeout(() => setBtnState("idle"), 8000);
      } else {
        addLine(`✗ ${data.error || "trigger failed"}`);
        setBtnState("error");
        setTimeout(() => setBtnState("idle"), 4000);
      }
    } catch (err) {
      addLine(`✗ network error: ${err.message}`);
      setBtnState("error");
      setTimeout(() => setBtnState("idle"), 4000);
    }
  };

  const btnLabel = btnState === "pending" ? "sending…"
                 : btnState === "ok"      ? "✓ done"
                 : btnState === "error"   ? "✗ failed"
                 : "▶ Trigger";

  return (
    <div className={styles.root}>
      {/* ── Header ── */}
      <div className={styles.header}>
        <div className={styles.title}>x402 Payment Flow</div>
        <button
          className={`${styles.triggerBtn} ${styles[btnState]}`}
          onClick={handleTrigger}
          disabled={btnState === "pending"}
        >
          {btnLabel}
        </button>
      </div>

      {/* ── Protocol steps ── */}
      <div className={styles.protocol}>
        <span className={styles.step}>BUYER</span>
        <span className={styles.arrow}>→</span>
        <span className={`${styles.step} ${styles.stepCode}`}>402</span>
        <span className={styles.arrow}>→</span>
        <span className={styles.step}>SIGN</span>
        <span className={styles.arrow}>→</span>
        <span className={styles.step}>SETTLE</span>
        <span className={styles.arrow}>→</span>
        <span className={`${styles.step} ${styles.stepOk}`}>200</span>
      </div>

      {/* ── Log output ── */}
      <div className={styles.output} ref={outputRef}>
        {lines.length === 0
          ? <div className={styles.empty}>press <strong>▶ Trigger</strong> to run a payment round</div>
          : lines.map(({ id, line, ts: lineTs }) => (
            <div key={id} className={styles.line}>
              <span className={styles.lineTs}>{lineTs}</span>
              <span className={styles.lineText}>{line}</span>
            </div>
          ))
        }
      </div>
    </div>
  );
}
