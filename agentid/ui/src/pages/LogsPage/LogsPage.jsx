import { useState, useEffect, useCallback, useRef } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./LogsPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const LEVEL_COLORS = {
  ERROR:   { bg: "rgba(239,68,68,0.12)",  border: "rgba(239,68,68,0.35)",  text: "#fca5a5" },
  WARNING: { bg: "rgba(245,158,11,0.12)", border: "rgba(245,158,11,0.35)", text: "#fcd34d" },
  INFO:    { bg: "rgba(20,184,166,0.10)", border: "rgba(20,184,166,0.3)",  text: "#2dd4bf" },
  DEBUG:   { bg: "rgba(107,114,128,0.1)", border: "rgba(107,114,128,0.25)",text: "#9ca3af" },
};

const LEVEL_OPTIONS = ["ERROR", "WARNING", "INFO", "DEBUG"];

const TIME_PRESETS = [
  { label: "15m", ms: 15 * 60 * 1000 },
  { label: "1h",  ms: 60 * 60 * 1000 },
  { label: "6h",  ms: 6 * 60 * 60 * 1000 },
  { label: "24h", ms: 24 * 60 * 60 * 1000 },
  { label: "All", ms: 0 },
];

function levelColor(level) {
  return LEVEL_COLORS[level?.toUpperCase()] || LEVEL_COLORS.INFO;
}

function Highlight({ text, term }) {
  if (!term || !text) return <>{text || ""}</>;
  const lower = text.toLowerCase();
  const lowerTerm = term.toLowerCase();
  const parts = [];
  let last = 0, idx;
  while ((idx = lower.indexOf(lowerTerm, last)) !== -1) {
    if (idx > last) parts.push(<span key={`s${last}`}>{text.slice(last, idx)}</span>);
    parts.push(<mark key={`m${idx}`} className={styles.highlight}>{text.slice(idx, idx + term.length)}</mark>);
    last = idx + term.length;
  }
  if (last < text.length) parts.push(<span key={`e${last}`}>{text.slice(last)}</span>);
  return <>{parts}</>;
}

function formatTs(ts) {
  if (!ts) return "—";
  try {
    const d = new Date(ts);
    return d.toLocaleTimeString("en-GB", { hour12: false }) + "." +
      String(d.getMilliseconds()).padStart(3, "0");
  } catch {
    return ts;
  }
}

function LogRow({ entry, textQuery }) {
  const c = levelColor(entry.level);
  return (
    <div className={styles.logRow}>
      <span className={styles.logTs}>{formatTs(entry.ts)}</span>
      <span
        className={styles.logLevel}
        style={{ background: c.bg, border: `1px solid ${c.border}`, color: c.text }}
      >
        {entry.level || "INFO"}
      </span>
      <span className={styles.logSource}>{entry.source || "—"}</span>
      <span className={styles.logMsg}>
        <Highlight text={entry.msg || ""} term={textQuery} />
      </span>
    </div>
  );
}

// ── Tag Chip system ───────────────────────────────────────────────────────────

const TAG_COLORS = {
  text:   { bg: "rgba(59,130,246,0.15)",  border: "rgba(59,130,246,0.4)",  text: "#93c5fd" },
  level:  { bg: "rgba(245,158,11,0.15)", border: "rgba(245,158,11,0.4)",  text: "#fcd34d" },
  source: { bg: "rgba(139,92,246,0.15)", border: "rgba(139,92,246,0.4)",  text: "#c4b5fd" },
  after:  { bg: "rgba(16,185,129,0.12)", border: "rgba(16,185,129,0.35)", text: "#6ee7b7" },
  before: { bg: "rgba(16,185,129,0.12)", border: "rgba(16,185,129,0.35)", text: "#6ee7b7" },
};

function Chip({ tag, onRemove }) {
  const c = TAG_COLORS[tag.type] || TAG_COLORS.text;
  const label = tag.type === "text" ? tag.value
    : `${tag.type}:${tag.type === "after" || tag.type === "before" ? tag.value.slice(0,16).replace("T"," ") : tag.value}`;
  return (
    <span className={styles.chip} style={{ background: c.bg, border: `1px solid ${c.border}`, color: c.text }}>
      {label}
      <button className={styles.chipX} onClick={() => onRemove(tag.id)} aria-label="Remove filter">×</button>
    </span>
  );
}

// ── Main page ─────────────────────────────────────────────────────────────────

let _chipId = 0;
function mkId() { return ++_chipId; }

export default function LogsPage() {
  const [tags, setTags]             = useState([]);
  const [inputVal, setInputVal]     = useState("");
  const [suggestions, setSugs]      = useState([]);
  const [sources, setSources]       = useState([]);
  const [entries, setEntries]       = useState([]);
  const [count, setCount]           = useState(0);
  const [loading, setLoading]       = useState(false);
  const [liveMode, setLiveMode]     = useState(false);
  const [lastTs, setLastTs]         = useState("");
  const [activePreset, setPreset]   = useState("All");
  const inputRef = useRef(null);
  const listRef  = useRef(null);
  const liveRef  = useRef(false);
  liveRef.current = liveMode;

  // Fetch available sources for autocomplete
  useEffect(() => {
    fetch(`${MW}/api/admin/logs/sources`)
      .then(r => r.json())
      .then(d => setSources(d.sources || []))
      .catch(() => {});
  }, []);

  // Build URL params from current tags
  function buildParams(overrideAfter) {
    const p = new URLSearchParams({ limit: "500" });
    let textQ = "";
    for (const t of tags) {
      if (t.type === "text")   textQ = t.value;
      if (t.type === "level")  p.set("level", t.value);
      if (t.type === "source") p.set("source", t.value);
      if (t.type === "after")  p.set("after", overrideAfter ?? t.value);
      if (t.type === "before") p.set("before", t.value);
    }
    if (textQ) p.set("q", textQ);
    if (overrideAfter && !tags.find(t => t.type === "after")) p.set("after", overrideAfter);
    return p;
  }

  const fetchLogs = useCallback(async (appendMode = false, afterTs = "") => {
    setLoading(true);
    try {
      const params = buildParams(afterTs || undefined);
      const res = await fetch(`${MW}/api/admin/logs?${params}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const d = await res.json();
      if (appendMode) {
        setEntries(prev => {
          const merged = [...d.entries.reverse(), ...prev];
          return merged.slice(0, 2000);
        });
      } else {
        setEntries(d.entries || []);
        setCount(d.count || 0);
      }
      if (d.entries?.length) {
        const newest = d.entries.reduce((a, b) => a.ts > b.ts ? a : b);
        setLastTs(newest.ts);
      }
    } catch {
      // silent — no error banner for poll failures
    } finally {
      setLoading(false);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tags]);

  // Initial load + reload on tag change
  useEffect(() => {
    fetchLogs();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tags]);

  // Live tail polling
  useEffect(() => {
    if (!liveMode) return;
    const id = setInterval(() => {
      if (!liveRef.current) return;
      fetchLogs(true, lastTs);
    }, 2000);
    return () => clearInterval(id);
  }, [liveMode, lastTs, fetchLogs]);

  // Auto-scroll to top when live (newest entries added there)
  useEffect(() => {
    if (liveMode && listRef.current) {
      listRef.current.scrollTop = 0;
    }
  }, [entries, liveMode]);

  // ── Tag management ──────────────────────────────────────────────────────────

  function addTag(type, value) {
    setTags(prev => {
      // Replace existing tag of same type (except text which stacks? no, replace too)
      const filtered = prev.filter(t => t.type !== type);
      return [{ id: mkId(), type, value }, ...filtered];
    });
    setInputVal("");
    setSugs([]);
    inputRef.current?.focus();
  }

  function removeTag(id) {
    setTags(prev => prev.filter(t => t.id !== id));
  }

  function clearAll() {
    setTags([]);
    setInputVal("");
    setSugs([]);
    setPreset("All");
  }

  // ── Input / autocomplete ────────────────────────────────────────────────────

  function handleInput(val) {
    setInputVal(val);
    const low = val.toLowerCase();
    if (low.startsWith("level:")) {
      const partial = val.slice(6).toLowerCase();
      setSugs(LEVEL_OPTIONS
        .filter(l => l.toLowerCase().startsWith(partial))
        .map(l => ({ label: `level:${l}`, type: "level", value: l }))
      );
    } else if (low.startsWith("source:")) {
      const partial = val.slice(7).toLowerCase();
      const opts = sources.length ? sources : ["middleware", "seed", "buyer", "attack", "reset"];
      setSugs(opts
        .filter(s => s.toLowerCase().startsWith(partial))
        .map(s => ({ label: `source:${s}`, type: "source", value: s }))
      );
    } else if (val.length > 0) {
      setSugs([
        { label: `Search: "${val}"`, type: "text", value: val },
        { label: `level:${val.toUpperCase()}`, type: "level", value: val.toUpperCase(), show: LEVEL_OPTIONS.includes(val.toUpperCase()) },
      ].filter(s => s.show !== false));
    } else {
      setSugs([]);
    }
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && inputVal.trim()) {
      const low = inputVal.toLowerCase();
      if (low.startsWith("level:")) {
        const v = inputVal.slice(6).toUpperCase();
        if (LEVEL_OPTIONS.includes(v)) { addTag("level", v); return; }
      }
      if (low.startsWith("source:")) {
        addTag("source", inputVal.slice(7)); return;
      }
      addTag("text", inputVal.trim());
    }
    if (e.key === "Backspace" && !inputVal && tags.length) {
      setTags(prev => prev.slice(1));
    }
    if (e.key === "Escape") {
      setSugs([]);
      setInputVal("");
    }
  }

  // ── Time preset ─────────────────────────────────────────────────────────────

  function applyPreset(preset) {
    setPreset(preset.label);
    setTags(prev => {
      const filtered = prev.filter(t => t.type !== "after" && t.type !== "before");
      if (preset.ms === 0) return filtered;
      const after = new Date(Date.now() - preset.ms).toISOString();
      return [{ id: mkId(), type: "after", value: after }, ...filtered];
    });
  }

  // ── Export ─────────────────────────────────────────────────────────────────

  function exportJsonl() {
    const blob = new Blob(entries.map(e => JSON.stringify(e) + "\n"), { type: "application/x-ndjson" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `agentid-logs-${new Date().toISOString().slice(0, 10)}.jsonl`;
    a.click();
  }

  // ── Derived values ─────────────────────────────────────────────────────────
  const textTag   = tags.find(t => t.type === "text");
  const textQuery = textTag?.value || "";

  return (
    <div className={styles.root}>
      {/* ── Header ────────────────────────────────────────────────────────── */}
      <div className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>Logs</h1>
          <InfoTip
            text="Structured JSONL logs from all app processes: middleware requests, seed scripts, buyer loop, attack scripts, and reset. New logs from subprocesses appear here in real time when Live Tail is on."
            position="bottom"
          />
        </div>
        <div className={styles.headerRight}>
          <button
            className={`${styles.liveBtn} ${liveMode ? styles.liveBtnActive : ""}`}
            onClick={() => setLiveMode(v => !v)}
          >
            <span className={`${styles.liveDot} ${liveMode ? styles.liveDotOn : ""}`} />
            {liveMode ? "Live Tail ON" : "Live Tail OFF"}
          </button>
          <button className={styles.refreshBtn} onClick={() => fetchLogs()} disabled={loading}>
            {loading ? "…" : "↻"}
          </button>
          <button className={styles.exportBtn} onClick={exportJsonl} disabled={!entries.length}>
            ↓ Export
          </button>
        </div>
      </div>

      {/* ── Search bar with chips ─────────────────────────────────────────── */}
      <div className={styles.searchBar} onClick={() => inputRef.current?.focus()}>
        {tags.map(t => <Chip key={t.id} tag={t} onRemove={removeTag} />)}
        <input
          ref={inputRef}
          className={styles.searchInput}
          value={inputVal}
          onChange={e => handleInput(e.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={() => setTimeout(() => setSugs([]), 150)}
          placeholder={tags.length ? "" : 'Search… or type level:ERROR · source:seed · or press Enter'}
          spellCheck={false}
        />
        {tags.length > 0 && (
          <button className={styles.clearBtn} onClick={clearAll} title="Clear all filters">✕</button>
        )}

        {/* Autocomplete dropdown */}
        {suggestions.length > 0 && (
          <div className={styles.dropdown}>
            {suggestions.map((s, i) => (
              <button
                key={i}
                className={styles.dropdownItem}
                onMouseDown={() => addTag(s.type, s.value)}
              >
                {s.label}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* ── Quick filters ─────────────────────────────────────────────────── */}
      <div className={styles.quickRow}>
        <div className={styles.levelBtns}>
          {LEVEL_OPTIONS.map(l => {
            const c = levelColor(l);
            const active = tags.some(t => t.type === "level" && t.value === l);
            return (
              <button
                key={l}
                className={styles.levelBtn}
                style={active ? { background: c.bg, border: `1px solid ${c.border}`, color: c.text } : undefined}
                onClick={() => active ? setTags(prev => prev.filter(t => !(t.type === "level" && t.value === l))) : addTag("level", l)}
              >
                {l}
              </button>
            );
          })}
        </div>

        <div className={styles.divider} />

        <div className={styles.presetBtns}>
          <span className={styles.presetLabel}>
            Time:
            <InfoTip text="Filters log entries by timestamp. 'All' loads the last 500 entries across all log files (newest first). Presets add an 'after:' tag automatically." position="top" />
          </span>
          {TIME_PRESETS.map(p => (
            <button
              key={p.label}
              className={`${styles.presetBtn} ${activePreset === p.label ? styles.presetActive : ""}`}
              onClick={() => applyPreset(p)}
            >
              {p.label}
            </button>
          ))}
        </div>

        <div className={styles.divider} />

        <div className={styles.sourceBtns}>
          <span className={styles.presetLabel}>Source:</span>
          {(sources.length ? sources : ["middleware", "seed", "buyer", "attack", "reset"]).map(s => {
            const active = tags.some(t => t.type === "source" && t.value === s);
            return (
              <button
                key={s}
                className={`${styles.sourceBtn} ${active ? styles.sourceBtnActive : ""}`}
                onClick={() => active ? setTags(prev => prev.filter(t => !(t.type === "source" && t.value === s))) : addTag("source", s)}
              >
                {s}
              </button>
            );
          })}
        </div>
      </div>

      {/* ── Result count ─────────────────────────────────────────────────── */}
      <div className={styles.countRow}>
        <span className={styles.count}>
          {entries.length === 500 ? "500+ entries (limit reached)" : `${entries.length} entries`}
        </span>
        {liveMode && (
          <span className={styles.liveIndicator}>
            <span className={styles.liveDotSm} /> polling every 2s
          </span>
        )}
      </div>

      {/* ── Log list ──────────────────────────────────────────────────────── */}
      <div className={styles.logList} ref={listRef}>
        {entries.length === 0 && !loading && (
          <div className={styles.empty}>
            No log entries match your filters.{" "}
            {tags.length > 0 ? "Clear filters to see all logs." : "Start the middleware and run some tasks."}
          </div>
        )}
        {entries.map((e, i) => (
          <LogRow key={`${e.ts}-${i}`} entry={e} textQuery={textQuery} />
        ))}
      </div>
    </div>
  );
}
