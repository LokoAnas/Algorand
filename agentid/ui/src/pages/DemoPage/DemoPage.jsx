import { useEffect, useState, useCallback } from "react";
import { useDispatch } from "react-redux";
import { fetchDashboardRequest, startLiveRefresh, stopLiveRefresh } from "../../store/dashboard/dashboard.actions";
import TerminalPanel from "../../components/TerminalPanel/TerminalPanel";
import AgentComparison from "../../components/Dashboard/AgentComparison";
import LoraPanel from "../../components/LoraPanel/LoraPanel";
import ScoreDetail from "../../components/ScoreDetail/ScoreDetail";
import X402Panel from "../../components/X402Panel/X402Panel";
import NetworkBadge from "../../components/shared/NetworkBadge/NetworkBadge";
import styles from "./DemoPage.module.scss";

// ── Demo script beats ─────────────────────────────────────────────────────────
const SCRIPT = [
  { time: "0:00",  beat: "Open demo. All 4 panels loaded.",                    note: "Check Terminal dot → green." },
  { time: "0:30",  beat: "Buyer loop running. Watch Panel A.",                 note: "Green 'ok' lines appear — settlements streaming." },
  { time: "1:00",  beat: "USDC settlement fires.",                             note: "Panel A: blue/white settlement line." },
  { time: "1:15",  beat: "EURO settlement fires. Gold lines in Panel A.",      note: "Panel D: gold EURO chip appears. Point to it." },
  { time: "1:30",  beat: "xALGO stake card live in Panel D.",                  note: "Green APY pill. '500 ALGO → Folks Finance'." },
  { time: "1:45",  beat: "Open Disputes tab → ⚡ Launch Attacker.",            note: "Or use Control tab → attack task." },
  { time: "2:00",  beat: "Attacker score drops. Panel B: red flash.",          note: "DECLINING badge + red tint on comparison card." },
  { time: "2:30",  beat: "Dispute ratio rises. Show Protocol chose Seller-A.", note: "ELITE vs SCOUT clearly visible from across room." },
  { time: "3:00",  beat: "Panel D: EURO attestation + partner chip row.",      note: "Point to Quantos + Folks Finance chips at bottom." },
  { time: "3:30",  beat: "Panel C: live Algorand transactions.",               note: "x402 flow: Buyer → middleware → score check → payment." },
  { time: "4:00",  beat: "Score sparkline — grew during demo.",                note: "History arc shows score trajectory." },
  { time: "4:30",  beat: "Q&A.",                                               note: "Key claim: AI agent reputation, on-chain, permissionless." },
];

// ── Presenter overlay ─────────────────────────────────────────────────────────
function PresenterOverlay() {
  const [open, setOpen]           = useState(false);
  const [active, setActive]       = useState(0);

  const toggle = useCallback(() => setOpen(o => !o), []);

  useEffect(() => {
    function onKey(e) {
      if (e.key === "p" || e.key === "P") toggle();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [toggle]);

  return (
    <>
      {/* Tab — always visible on right edge */}
      <button className={styles.overlayTab} onClick={toggle} title="Press P to toggle presenter overlay">
        {open ? "✕" : "P"}
      </button>

      {/* Slide-out drawer */}
      <div className={`${styles.overlay} ${open ? styles.overlayOpen : ""}`}>
        <div className={styles.overlayHeader}>
          <span className={styles.overlayTitle}>Presenter Script</span>
          <button className={styles.overlayClose} onClick={toggle}>✕</button>
        </div>
        <div className={styles.scriptList}>
          {SCRIPT.map((item, i) => (
            <div
              key={i}
              className={`${styles.scriptItem} ${active === i ? styles.scriptActive : ""}`}
              onClick={() => setActive(i)}
            >
              <span className={styles.scriptTime}>{item.time}</span>
              <div className={styles.scriptContent}>
                <span className={styles.scriptBeat}>{item.beat}</span>
                {item.note && <span className={styles.scriptNote}>{item.note}</span>}
              </div>
            </div>
          ))}
        </div>
        <div className={styles.overlayFooter}>
          <button
            className={styles.navBtn}
            onClick={() => setActive(a => Math.max(0, a - 1))}
            disabled={active === 0}
          >← Prev</button>
          <span className={styles.stepCounter}>{active + 1} / {SCRIPT.length}</span>
          <button
            className={styles.navBtn}
            onClick={() => setActive(a => Math.min(SCRIPT.length - 1, a + 1))}
            disabled={active === SCRIPT.length - 1}
          >Next →</button>
        </div>
      </div>
    </>
  );
}

export default function DemoPage() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchDashboardRequest());
    dispatch(startLiveRefresh());
    return () => dispatch(stopLiveRefresh());
  }, []);

  return (
    <div className={styles.root}>
      <PresenterOverlay />

      {/* ── Header bar ─────────────────────────────────────────────────────── */}
      <div className={styles.header}>
        <div className={styles.brand}>
          <span className={styles.logo}>AgentID</span>
          <span className={styles.tagline}>Proof-of-Excellence Protocol · Algorand Testnet</span>
        </div>
        <div className={styles.headerRight}>
          <NetworkBadge />
          <span className={styles.demoBadge}>LIVE DEMO</span>
        </div>
      </div>

      {/* ── 4-panel grid ───────────────────────────────────────────────────── */}
      <div className={styles.grid}>

        {/* Panel A — Terminal */}
        <div className={`${styles.panel} ${styles.panelA}`}>
          <span className={styles.panelLabel}>A — Terminal</span>
          <TerminalPanel />
        </div>

        {/* Panel B — Agent Trust Comparison */}
        <div className={`${styles.panel} ${styles.panelB}`}>
          <span className={styles.panelLabel}>B — Agent Trust Comparison</span>
          <div className={styles.scrollable}>
            <AgentComparison />
          </div>
        </div>

        {/* Panel C — Algorand Explorer */}
        <div className={`${styles.panel} ${styles.panelC}`}>
          <span className={styles.panelLabel}>C — Algorand Block Explorer</span>
          <LoraPanel />
        </div>

        {/* Panel D + E — bottom-right split */}
        <div className={styles.panelDE}>

          {/* Panel D — Seller-A Reputation Detail */}
          <div className={`${styles.panel} ${styles.panelD}`}>
            <span className={styles.panelLabel}>D — Reputation Detail</span>
            <div className={styles.scrollable}>
              <ScoreDetail />
            </div>
          </div>

          {/* Panel E — x402 Payment Flow */}
          <div className={`${styles.panel} ${styles.panelE}`}>
            <span className={styles.panelLabel}>E — x402 Flow</span>
            <X402Panel />
          </div>

        </div>

      </div>
    </div>
  );
}
