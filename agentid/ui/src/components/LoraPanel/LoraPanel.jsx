import { useState, useEffect } from "react";
import { ExternalLink } from "lucide-react";
import styles from "./LoraPanel.module.scss";

// ── x402 Payment Flow Diagram ─────────────────────────────────────────────────

const FLOW_STEPS = [
  { id: 0, label: "Buyer Agent",    sub: "AI caller",         colour: "#3b82f6" },
  { id: 1, label: "x402 Request",   sub: "402 header check",  colour: "#9ca3af" },
  { id: 2, label: "Middleware",      sub: "score gate",        colour: "#14b8a6" },
  { id: 3, label: "Score Check",    sub: "AgentID contract",  colour: "#f59e0b" },
  { id: 4, label: "Payment Auth",   sub: "USDC / EURO",       colour: "#10b981" },
  { id: 5, label: "Seller + Headers", sub: "X-AgentID-* resp", colour: "#8b5cf6" },
];

function X402Flow() {
  const [active, setActive] = useState(0);

  useEffect(() => {
    const id = setInterval(() => setActive(a => (a + 1) % FLOW_STEPS.length), 1100);
    return () => clearInterval(id);
  }, []);

  return (
    <div className={styles.flowWrap}>
      <div className={styles.flowTitle}>x402 Payment Protocol Flow</div>
      <div className={styles.flow}>
        {FLOW_STEPS.map((step, i) => {
          const isActive = active === i;
          const isPast   = active > i || (active === 0 && i === FLOW_STEPS.length - 1);
          return (
            <div key={step.id} className={styles.flowPart}>
              <div
                className={`${styles.flowNode} ${isActive ? styles.flowActive : ""} ${isPast ? styles.flowPast : ""}`}
                style={isActive ? { borderColor: step.colour, background: `${step.colour}18`, color: step.colour } : {}}
              >
                <span className={styles.flowLabel}>{step.label}</span>
                <span className={styles.flowSub}>{step.sub}</span>
              </div>
              {i < FLOW_STEPS.length - 1 && (
                <div
                  className={`${styles.flowArrow} ${active > i ? styles.flowArrowLit : ""}`}
                  style={active > i ? { color: FLOW_STEPS[i].colour } : {}}
                >
                  →
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

const APP_ID   = import.meta.env.VITE_CONTRACT_APP_ID || "";
const LORA_BASE = "https://lora.algokit.io/testnet";

export default function LoraPanel() {
  const [iframeError, setIframeError] = useState(false);

  const appUrl  = APP_ID ? `${LORA_BASE}/application/${APP_ID}` : LORA_BASE;
  const txnsUrl = APP_ID ? `${LORA_BASE}/application/${APP_ID}/transactions` : LORA_BASE;

  const openLora = () => window.open(appUrl,  "_blank", "noopener,noreferrer");
  const openTxns = () => window.open(txnsUrl, "_blank", "noopener,noreferrer");

  return (
    <div className={styles.root}>
      <div className={styles.controls}>
        <div className={styles.appId}>
          <span className={styles.appIdLabel}>Contract App ID</span>
          <span className={styles.appIdValue}>
            {APP_ID
              ? <a href={appUrl} target="_blank" rel="noopener noreferrer" className={styles.appIdLink}>{APP_ID}</a>
              : <span className={styles.placeholder}>— set VITE_CONTRACT_APP_ID —</span>
            }
          </span>
        </div>
        <div className={styles.buttons}>
          <button className={styles.btnPrimary} onClick={openLora}>
            <ExternalLink size={13} strokeWidth={2.5} />
            Open Lora
          </button>
          {APP_ID && (
            <button className={styles.btnSecondary} onClick={openTxns}>
              Transactions ↗
            </button>
          )}
        </div>
      </div>

      {iframeError ? (
        <div className={styles.fallbackWithFlow}>
          <div className={styles.fallbackTop}>
            <div className={styles.fallbackIcon}>🔗</div>
            <p className={styles.fallbackTitle}>Lora blocks iframe embedding</p>
            <p className={styles.fallbackSub}>Use the button above to open in a new tab.</p>
          </div>
          <X402Flow />
        </div>
      ) : (
        <>
          <iframe
            className={styles.iframe}
            src={appUrl}
            title="Algorand Explorer — Lora"
            sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox"
            onError={() => setIframeError(true)}
          />
          <X402Flow />
        </>
      )}
    </div>
  );
}
