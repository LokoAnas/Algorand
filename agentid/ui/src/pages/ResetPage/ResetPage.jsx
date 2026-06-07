import { useState } from "react";
import TerminalPanel from "../../components/TerminalPanel/TerminalPanel";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./ResetPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const WHAT_GETS_WIPED = [
  "All agent score box storage (settlement history, signals, tier)",
  "All dispute records per agent",
  "All stake records per agent",
  "All attestation flags (EURO, sandbox, genesis)",
  "Sandbox certification status",
];

const WHAT_STAYS = [
  "Wallet addresses and mnemonics (untouched)",
  "Contract deployment (app ID unchanged)",
  "Testnet ALGO balances",
  "xALGO token balances in Folks Finance",
];

export default function ResetPage() {
  const [confirmText, setConfirmText] = useState("");
  const [running, setRunning]         = useState(false);
  const [result, setResult]           = useState(null);
  const [error, setError]             = useState(null);

  const canReset = confirmText === "RESET" && !running;

  async function handleReset() {
    if (!canReset) return;
    setRunning(true);
    setResult(null);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/reset`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ confirmation: "RESET" }),
      });
      const d = await res.json();
      if (d.ok) {
        setResult("Reset triggered — watch terminal for progress.");
        setConfirmText("");
      } else {
        setError(d.error || "Unknown error");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <h1 className={styles.title}>⚠ Reset Testnet State</h1>
        <InfoTip
          text="Use between demo rehearsals to wipe all on-chain agent history and start fresh. Does NOT delete wallets or re-deploy the contract."
          position="bottom"
        />
      </div>

      <div className={styles.warningBanner}>
        <span className={styles.warningIcon}>⚠</span>
        <p>
          This is <strong>irreversible</strong>. All on-chain agent records will be cleared.
          You will need to re-run all seed scripts before the next demo.
        </p>
      </div>

      <div className={styles.twoCol}>
        {/* What gets wiped */}
        <div className={styles.impactCard}>
          <h2 className={styles.impactTitle} style={{ color: "#ef4444" }}>
            Will be deleted
            <InfoTip text="These are stored in AVM box storage on the deployed contract. Clearing them resets all agent scores to zero." position="right" />
          </h2>
          <ul className={styles.impactList}>
            {WHAT_GETS_WIPED.map(item => (
              <li key={item} className={`${styles.impactItem} ${styles.bad}`}>
                <span>✗</span> {item}
              </li>
            ))}
          </ul>
        </div>

        {/* What stays */}
        <div className={styles.impactCard}>
          <h2 className={styles.impactTitle} style={{ color: "#10b981" }}>
            Will be preserved
            <InfoTip text="Wallets, balances, and the deployed contract are untouched. Only the box storage data is cleared." position="left" />
          </h2>
          <ul className={styles.impactList}>
            {WHAT_STAYS.map(item => (
              <li key={item} className={`${styles.impactItem} ${styles.good}`}>
                <span>✓</span> {item}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Confirmation form */}
      <div className={styles.confirmCard}>
        <h2 className={styles.confirmTitle}>
          Confirm Reset
          <InfoTip text="Type RESET exactly (all caps) to unlock the button. This prevents accidental clicks." position="right" />
        </h2>
        <p className={styles.confirmInstr}>
          Type <code className={styles.code}>RESET</code> to confirm:
        </p>
        <input
          className={`${styles.confirmInput} ${confirmText === "RESET" ? styles.inputReady : ""}`}
          value={confirmText}
          onChange={e => setConfirmText(e.target.value)}
          placeholder="Type RESET here"
          spellCheck={false}
          autoComplete="off"
          disabled={running}
        />
        <button
          className={`${styles.resetBtn} ${canReset ? styles.resetBtnActive : ""}`}
          onClick={handleReset}
          disabled={!canReset}
        >
          {running ? "Resetting…" : "Wipe All Agent Records"}
        </button>
        {result && <p className={styles.successMsg}>✓ {result}</p>}
        {error  && <p className={styles.errorMsg}>✗ {error}</p>}
      </div>

      {/* Terminal */}
      <section className={styles.terminalSection}>
        <h2 className={styles.sectionTitle}>Output</h2>
        <div className={styles.terminalWrap}>
          <TerminalPanel />
        </div>
      </section>
    </div>
  );
}
