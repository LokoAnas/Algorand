import { useState } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./ApiPlaygroundPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const QUICK_ADDRS = [
  { label: "Seller-A", key: "VITE_SELLER_A_ADDRESS" },
  { label: "Seller-B", key: "VITE_SELLER_B_ADDRESS" },
];

export default function ApiPlaygroundPage() {
  const [address, setAddress]   = useState("");
  const [result, setResult]     = useState(null);
  const [headers, setHeaders]   = useState(null);
  const [latency, setLatency]   = useState(null);
  const [status, setStatus]     = useState(null);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);

  async function runQuery(addr) {
    const q = addr || address.trim();
    if (!q) return;
    setLoading(true);
    setResult(null);
    setHeaders(null);
    setError(null);

    const t0 = performance.now();
    try {
      const res = await fetch(`${MW}/api/trust/query?agent=${encodeURIComponent(q)}`, {
        headers: { Accept: "application/json" },
      });
      const ms = Math.round(performance.now() - t0);
      setLatency(ms);
      setStatus(res.status);

      const hdrs = {};
      res.headers.forEach((v, k) => {
        const kl = k.toLowerCase();
        if (kl.startsWith("x-agentid") || kl === "payment-required") hdrs[k] = v;
      });
      setHeaders(hdrs);

      const text = await res.text();
      let parsed;
      try { parsed = JSON.parse(text); } catch { parsed = { _raw: text }; }

      // If 402 with empty body, decode the payment-required header and show it as the result
      if (res.status === 402 && hdrs["payment-required"] && (!parsed || Object.keys(parsed).length === 0)) {
        try {
          const decoded = JSON.parse(atob(hdrs["payment-required"].replace(/-/g,'+').replace(/_/g,'/')));
          parsed = { _x402: "Payment Required — decoded payment-required header:", ...decoded };
        } catch { /* leave as-is */ }
      }
      setResult(parsed);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    runQuery();
  }

  const curlCmd = `curl "${MW}/api/trust/query?agent=${address || '<address>'}" \\
  -H "Accept: application/json"`;

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>API Playground</h1>
          <p className={styles.subtitle}>
            Send live trust query requests and inspect the full response — body, headers, latency.
          </p>
        </div>
        <InfoTip
          text="This calls the actual middleware endpoint your agents use. Good for showing judges the API works in real time and checking what X-AgentID-* headers are returned."
          position="bottom"
        />
      </div>

      {/* ── Input ──────────────────────────────────────────────────────────── */}
      <div className={styles.inputCard}>
        <div className={styles.endpointRow}>
          <span className={styles.method}>GET</span>
          <span className={styles.endpoint}>{MW}/api/trust/query</span>
          <InfoTip
            text="The X402-gated trust query endpoint. Returns the full ScoreResult for any registered agent. Costs $0.01 USDC per call when X402 is active."
            position="bottom"
          />
        </div>

        <div className={styles.quickBtns}>
          {QUICK_ADDRS.map(q => {
            const addr = import.meta.env[q.key] || "";
            return (
              <button
                key={q.label}
                className={styles.quickBtn}
                onClick={() => { setAddress(addr); runQuery(addr); }}
                disabled={!addr}
                title={addr || "Not configured"}
              >
                {q.label}
              </button>
            );
          })}
        </div>

        <form className={styles.form} onSubmit={handleSubmit}>
          <input
            className={styles.input}
            value={address}
            onChange={e => setAddress(e.target.value)}
            placeholder="Algorand address (58 chars)…"
            maxLength={58}
            spellCheck={false}
          />
          <button
            type="submit"
            className={styles.submitBtn}
            disabled={address.trim().length !== 58 || loading}
          >
            {loading ? "Querying…" : "▶ Send"}
          </button>
        </form>

        {/* curl command */}
        <div className={styles.curlBlock}>
          <span className={styles.curlLabel}>
            curl equivalent
            <InfoTip text="You can run this exact command in any terminal to test the API without the UI." position="right" />
          </span>
          <pre className={styles.curlCode}>{curlCmd}</pre>
        </div>
      </div>

      {error && <div className={styles.errorBanner}>✗ {error}</div>}

      {/* ── Response ───────────────────────────────────────────────────────── */}
      {result !== null && (
        <div className={styles.responseWrap}>
          {/* Status + latency bar */}
          <div className={styles.responseMeta}>
            <span className={`${styles.statusBadge} ${status === 200 ? styles.status200 : status === 402 ? styles.status402 : styles.statusOther}`}>
              HTTP {status}
            </span>
            <span className={styles.latency}>
              {latency}ms
              <InfoTip text="Round-trip time from browser to middleware and back. Includes network + contract read. Sub-100ms is the target." position="right" />
            </span>
            {status === 402 && (
              <span className={styles.paymentNote}>
                402 = Payment Required. Score in headers. Full body requires USDC payment.
                <InfoTip text="When X402 is active and the buyer's trust score is below the floor, the middleware returns 402 with the score in X-AgentID-* headers but blocks the full response body." position="right" />
              </span>
            )}
          </div>

          <div className={styles.twoCols}>
            {/* Body */}
            <div>
              <h3 className={styles.colTitle}>
                Response Body
                <InfoTip text="Full JSON ScoreResult including score, tier, all 5 signals, settlement count, disputes, stake, and attestations." position="right" />
              </h3>
              <pre className={styles.jsonBlock}>{JSON.stringify(result, null, 2)}</pre>
            </div>

            {/* Headers */}
            {headers && Object.keys(headers).length > 0 && (
              <div>
                <h3 className={styles.colTitle}>
                  X-AgentID-* Headers
                  <InfoTip text="These headers are injected into every response by the middleware, even on 402 responses. Clients can read score/tier/fee-rate without parsing the body." position="left" />
                </h3>
                <div className={styles.headersBlock}>
                  {Object.entries(headers).map(([k, v]) => (
                    <div key={k} className={styles.headerRow}>
                      <span className={styles.headerKey}>{k}</span>
                      <span className={styles.headerVal}>{v}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
