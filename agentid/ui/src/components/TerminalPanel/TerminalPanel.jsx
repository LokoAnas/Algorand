import { useEffect, useRef, useState, useCallback } from "react";
import styles from "./TerminalPanel.module.scss";

const MIDDLEWARE_URL = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";
const MAX_LINES = 200;
const RECONNECT_DELAY_MS = 500;

const KIND_CLASS = {
  ok:       styles.ok,
  error:    styles.error,
  warn:     styles.warn,
  attacker: styles.attacker,
  rule:     styles.rule,
  score:    styles.score,
  info:     styles.info,
  log:      styles.log,
  euro:     styles.euro,
  slash:    styles.slash,
  x402:     styles.x402,
};

function getTimestamp() {
  return new Date().toLocaleTimeString("en-US", { hour12: false });
}

export default function TerminalPanel() {
  const [lines, setLines]   = useState([]);
  const [status, setStatus] = useState("connecting");
  const [paused, setPaused] = useState(false);
  const esRef        = useRef(null);
  const pausedRef    = useRef(false);
  const pendingRef   = useRef([]);
  const containerRef = useRef(null);
  const userScrolled = useRef(false);

  const addLine = useCallback((line, kind) => {
    const entry = { id: `${Date.now()}-${Math.random()}`, line, kind, ts: getTimestamp() };
    if (pausedRef.current) {
      pendingRef.current.push(entry);
      return;
    }
    setLines(prev => {
      const next = [...prev, entry];
      return next.length > MAX_LINES ? next.slice(-MAX_LINES) : next;
    });
  }, []);

  const handleScroll = useCallback(() => {
    const el = containerRef.current;
    if (!el) return;
    userScrolled.current = (el.scrollHeight - el.scrollTop - el.clientHeight) > 60;
  }, []);

  useEffect(() => {
    if (!pausedRef.current && !userScrolled.current) {
      const el = containerRef.current;
      if (el) el.scrollTop = el.scrollHeight;
    }
  }, [lines]);

  const connect = useCallback(() => {
    if (esRef.current) esRef.current.close();
    setStatus("connecting");

    const es = new EventSource(`${MIDDLEWARE_URL}/api/stream/terminal`);
    esRef.current = es;

    es.onopen  = () => setStatus("connected");

    es.onmessage = (e) => {
      try {
        const { line, kind = "log" } = JSON.parse(e.data);
        if (line) addLine(line, kind);
      } catch { /* ignore */ }
    };

    es.onerror = () => {
      setStatus("reconnecting");
      es.close();
      esRef.current = null;
      setTimeout(connect, RECONNECT_DELAY_MS);
    };
  }, [addLine]);

  useEffect(() => {
    connect();
    return () => { if (esRef.current) { esRef.current.close(); esRef.current = null; } };
  }, [connect]);

  const handleClear = () => {
    setLines([]);
    pendingRef.current = [];
  };

  const handlePause = () => {
    const next = !paused;
    setPaused(next);
    pausedRef.current = next;
    if (!next && pendingRef.current.length > 0) {
      setLines(prev => {
        const combined = [...prev, ...pendingRef.current];
        pendingRef.current = [];
        return combined.length > MAX_LINES ? combined.slice(-MAX_LINES) : combined;
      });
    }
  };

  return (
    <div className={styles.root}>
      <div className={styles.toolbar}>
        <div className={styles.statusRow}>
          <span className={`${styles.dot} ${styles[status]}`} />
          <span className={styles.statusLabel}>{status}</span>
          {paused && <span className={styles.pauseBadge}>PAUSED</span>}
          {lines.length > 0 && (
            <span className={styles.lineCount}>{lines.length} lines</span>
          )}
        </div>
        <div className={styles.actions}>
          <button className={styles.btn} onClick={handlePause}>
            {paused ? "Resume" : "Pause"}
          </button>
          <button className={styles.btn} onClick={handleClear}>Clear</button>
          <button
            className={styles.btn}
            onClick={() => { if (esRef.current) esRef.current.close(); connect(); }}
          >
            Reconnect
          </button>
        </div>
      </div>

      <div className={styles.output} ref={containerRef} onScroll={handleScroll}>
        {lines.length === 0 && (
          <div className={styles.waiting}>
            <span className={styles.cursor}>█</span>{" "}waiting for agent output...
          </div>
        )}
        {lines.map(({ id, line, kind, ts }) => (
          <div key={id} className={`${styles.line} ${KIND_CLASS[kind] || styles.log}`}>
            <span className={styles.ts}>{ts}</span>
            <span className={styles.text}>{line}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
