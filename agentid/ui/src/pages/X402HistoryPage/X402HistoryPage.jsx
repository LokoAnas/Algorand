import { useState, useEffect, useCallback, useRef } from "react";
import styles from "./X402HistoryPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";
const EXPLORER_TX = "https://lora.algokit.io/testnet/transaction";
const USDC_DECIMALS = 6;

function shortAddr(addr) {
  if (!addr || addr.length < 10) return addr || "—";
  return `${addr.slice(0, 6)}…${addr.slice(-4)}`;
}

function fmtUsdc(micro) {
  if (!micro && micro !== 0) return "—";
  return `${(micro / 10 ** USDC_DECIMALS).toFixed(4)} USDC`;
}

function fmtTs(ts) {
  if (!ts) return "—";
  // unix timestamp (on-chain) vs ISO string (triggered)
  const d = typeof ts === "number" ? new Date(ts * 1000) : new Date(ts);
  if (isNaN(d.getTime())) return "—";
  return d.toLocaleString("en-GB", { dateStyle: "short", timeStyle: "medium", hour12: false });
}

function TxRow({ tx, buyerAddress }) {
  const isOnChain = tx.source === "on-chain";
  const explorerUrl = tx.txid ? `${EXPLORER_TX}/${tx.txid}` : null;

  return (
    <tr className={styles.row}>
      <td className={styles.tdTs}>{fmtTs(tx.ts)}</td>
      <td className={styles.tdBlock}>
        <span className={styles.block}>{tx.block || "—"}</span>
      </td>
      <td className={styles.tdAmount}>
        <span className={styles.amount}>{fmtUsdc(tx.amount_micro)}</span>
      </td>
      <td className={styles.tdAddr}>
        <span className={styles.addrPill} title={tx.seller}>{shortAddr(tx.seller)}</span>
      </td>
      <td className={styles.tdSource}>
        <span className={`${styles.sourceBadge} ${isOnChain ? styles.sourceOnChain : styles.sourceTrigger}`}>
          {isOnChain ? "on-chain" : "trigger"}
        </span>
      </td>
      <td className={styles.tdLink}>
        {explorerUrl
          ? <a className={styles.txLink} href={explorerUrl} target="_blank" rel="noopener noreferrer">↗ Lora</a>
          : <span className={styles.txLinkDash}>—</span>
        }
      </td>
    </tr>
  );
}

export default function X402HistoryPage() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState(null);
  const [live, setLive]       = useState(true);
  const liveRef               = useRef(true);
  liveRef.current = live;

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/x402/history`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setData(await res.json());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  // Live poll every 15s
  useEffect(() => {
    if (!live) return;
    const id = setInterval(() => { if (liveRef.current) fetchHistory(); }, 15_000);
    return () => clearInterval(id);
  }, [live, fetchHistory]);

  // Merge on-chain + triggered, dedupe by block+seller, sort newest first
  const allTxs = (() => {
    if (!data) return [];
    const seen = new Set();
    const merged = [];
    for (const tx of [...(data.history || []), ...(data.triggered || [])]) {
      const key = tx.txid || `${tx.block}-${tx.seller}-${tx.amount_micro}`;
      if (seen.has(key)) continue;
      seen.add(key);
      merged.push(tx);
    }
    return merged.sort((a, b) => {
      const ta = typeof a.ts === "number" ? a.ts : (new Date(a.ts).getTime() / 1000);
      const tb = typeof b.ts === "number" ? b.ts : (new Date(b.ts).getTime() / 1000);
      return tb - ta;
    });
  })();

  const totalMicro = allTxs.reduce((s, t) => s + (t.amount_micro || 0), 0);
  const onChainCount = allTxs.filter(t => t.source === "on-chain").length;

  return (
    <div className={styles.root}>
      {/* ── Header ── */}
      <div className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>x402 Payment History</h1>
          <span className={styles.subtitle}>
            Buyer → Seller · USDC micro-payments · Algorand Testnet
          </span>
        </div>
        <div className={styles.headerRight}>
          <button
            className={`${styles.liveBtn} ${live ? styles.liveBtnOn : ""}`}
            onClick={() => setLive(v => !v)}
          >
            <span className={`${styles.liveDot} ${live ? styles.liveDotOn : ""}`} />
            {live ? "Live ON" : "Live OFF"}
          </button>
          <button className={styles.refreshBtn} onClick={fetchHistory} disabled={loading}>
            {loading ? "…" : "↻ Refresh"}
          </button>
        </div>
      </div>

      {/* ── Addresses ── */}
      {data && (
        <div className={styles.addrRow}>
          <div className={styles.addrCard}>
            <span className={styles.addrLabel}>Buyer</span>
            <span className={styles.addrValue} title={data.buyer_address}>
              {shortAddr(data.buyer_address)}
            </span>
          </div>
          <span className={styles.addrArrow}>→</span>
          <div className={styles.addrCard}>
            <span className={styles.addrLabel}>Seller-A</span>
            <span className={styles.addrValue} title={data.seller_address}>
              {shortAddr(data.seller_address)}
            </span>
          </div>
          <span className={styles.addrArrow}>·</span>
          <div className={styles.addrCard}>
            <span className={styles.addrLabel}>Asset</span>
            <span className={styles.addrValue}>USDC ({data.usdc_asa_id})</span>
          </div>
        </div>
      )}

      {/* ── Stats ── */}
      <div className={styles.stats}>
        <div className={styles.stat}>
          <span className={styles.statVal}>{allTxs.length}</span>
          <span className={styles.statLabel}>Total payments</span>
        </div>
        <div className={styles.stat}>
          <span className={styles.statVal}>{fmtUsdc(totalMicro)}</span>
          <span className={styles.statLabel}>Total USDC paid</span>
        </div>
        <div className={styles.stat}>
          <span className={styles.statVal}>{onChainCount}</span>
          <span className={styles.statLabel}>On-chain confirmed</span>
        </div>
        <div className={styles.stat}>
          <span className={`${styles.statVal} ${styles.statSmall}`}>
            {data?.usdc_asa_id ?? "—"}
          </span>
          <span className={styles.statLabel}>USDC ASA ID</span>
        </div>
      </div>

      {/* ── Error banner ── */}
      {error && <div className={styles.errorBanner}>⚠ {error}</div>}
      {data?.indexer_error && (
        <div className={styles.warnBanner}>Indexer: {data.indexer_error}</div>
      )}

      {/* ── Table ── */}
      <div className={styles.tableWrap}>
        {allTxs.length === 0 && !loading ? (
          <div className={styles.empty}>
            No x402 payments recorded yet.{" "}
            Press <strong>▶ Trigger</strong> in the Demo panel or wait for the buyer loop to run.
          </div>
        ) : (
          <table className={styles.table}>
            <thead>
              <tr>
                <th className={styles.th}>Time</th>
                <th className={styles.th}>Block</th>
                <th className={styles.th}>Amount</th>
                <th className={styles.th}>Seller</th>
                <th className={styles.th}>Source</th>
                <th className={styles.th}>Explorer</th>
              </tr>
            </thead>
            <tbody>
              {allTxs.map((tx, i) => (
                <TxRow key={tx.txid || `${tx.block}-${i}`} tx={tx} buyerAddress={data?.buyer_address} />
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
