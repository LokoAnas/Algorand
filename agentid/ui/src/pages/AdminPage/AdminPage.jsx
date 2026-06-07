import { useState, useEffect, useCallback, useRef } from "react";
import TerminalPanel from "../../components/TerminalPanel/TerminalPanel";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./AdminPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

// ── Full Demo Reset ──────────────────────────────────────────────────────────
const RESET_SEQUENCE = [
  { key: "genesis",  label: "Seed Genesis Cohort"        },
  { key: "seller_a", label: "Seed Seller-A (52 txns · EURO · xALGO)" },
  { key: "seller_b", label: "Seed Seller-B (low-trust baseline)"     },
  { key: "buyer",    label: "Seed Buyer (22 txns · sandbox cert)"    },
];

function DemoResetSection() {
  // step index into RESET_SEQUENCE, -1 = idle
  const [activeStep, setActiveStep] = useState(-1);
  const [stepStatus, setStepStatus] = useState([]); // "pending"|"running"|"done"|"error" per step
  const [resetDone, setResetDone]   = useState(false);
  const [resetErr, setResetErr]     = useState(null);
  const abortRef = useRef(false);

  const isRunning = activeStep >= 0 && activeStep < RESET_SEQUENCE.length;

  async function waitUntilIdle(key, maxWait = 180_000) {
    const deadline = Date.now() + maxWait;
    while (Date.now() < deadline) {
      if (abortRef.current) return false;
      await new Promise(r => setTimeout(r, 3000));
      try {
        const res = await fetch(`${MW}/api/admin/running`);
        if (!res.ok) continue;
        const d = await res.json();
        if (!d.running?.includes(key)) return true;
      } catch { /* ignore */ }
    }
    return false; // timed out
  }

  async function runFullReset() {
    abortRef.current = false;
    setResetDone(false);
    setResetErr(null);
    setStepStatus(RESET_SEQUENCE.map(() => "pending"));

    for (let i = 0; i < RESET_SEQUENCE.length; i++) {
      if (abortRef.current) break;
      const { key } = RESET_SEQUENCE[i];
      setActiveStep(i);
      setStepStatus(prev => prev.map((s, j) => j === i ? "running" : s));

      try {
        const res = await fetch(`${MW}/api/admin/run`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ task: key }),
        });
        const d = await res.json();
        if (!d.ok) throw new Error(d.error || "Task rejected");
        const ok = await waitUntilIdle(key);
        if (!ok) throw new Error("Timed out waiting for task");
        setStepStatus(prev => prev.map((s, j) => j === i ? "done" : s));
      } catch (err) {
        setStepStatus(prev => prev.map((s, j) => j === i ? "error" : s));
        setResetErr(`Step ${i + 1} failed: ${err.message}`);
        setActiveStep(-1);
        return;
      }
    }

    setActiveStep(-1);
    setResetDone(true);
  }

  return (
    <section className={styles.section}>
      <h2 className={styles.sectionTitle}>
        Full Demo Reset
        <InfoTip text="Runs all seed tasks in sequence: genesis → Seller-A → Seller-B → Buyer. Each step waits for the previous task to complete before proceeding. Use 60 seconds before the demo." position="right" />
      </h2>
      <div className={styles.resetCard}>
        <div className={styles.resetTop}>
          <p className={styles.resetDesc}>
            One-click sequenced seed: genesis cohort → Seller-A (52 settlements, EURO, xALGO stake) → Seller-B (low-trust baseline) → Buyer (22 settlements). Waits for each task to complete.
          </p>
          <button
            className={styles.resetBtn}
            onClick={runFullReset}
            disabled={isRunning}
          >
            {isRunning ? "Resetting…" : "⟳ Full Reset"}
          </button>
        </div>

        {(stepStatus.length > 0 || resetDone) && (
          <div className={styles.resetStepper}>
            {RESET_SEQUENCE.map((step, i) => {
              const s = stepStatus[i] || "pending";
              return (
                <div
                  key={step.key}
                  className={[
                    styles.resetStep,
                    s === "running" ? styles.resetStepActive : "",
                    s === "done"    ? styles.resetStepDone   : "",
                    s === "error"   ? styles.resetStepFail   : "",
                  ].filter(Boolean).join(" ")}
                >
                  <span className={styles.stepIcon} />
                  <span className={styles.stepLabel}>{step.label}</span>
                </div>
              );
            })}
            {resetDone && <div className={styles.resetDone}>All steps complete — demo ready ✓</div>}
            {resetErr  && <div className={styles.resetError}>{resetErr}</div>}
          </div>
        )}
      </div>
    </section>
  );
}

const TASKS = [
  { key: "seller_a", label: "Seed Seller-A",    color: "#10b981", desc: "52 settlements · 500 ALGO stake · EURO attested", tip: "Creates 52 real on-chain settlement transactions with 25 diverse counterparties, stakes 500 ALGO via Folks Finance, and sets the EURO attestation flag. Takes ~3 min." },
  { key: "seller_b", label: "Seed Seller-B",    color: "#ef4444", desc: "6 settlements · 2 disputes · no stake",            tip: "Creates only 6 settlements with 2 counterparties (low diversity) and files 2 upheld disputes. Produces a low score (28–35) as a demo contrast to Seller-A." },
  { key: "buyer",    label: "Seed Buyer",        color: "#3b82f6", desc: "22 settlements · sandbox cert",                   tip: "Creates 22 clean settlements across 15 counterparties and issues a sandbox certificate (1 scenario pass). Target score ≥60 (Trusted tier)." },
  { key: "genesis",  label: "Seed Genesis",      color: "#8b5cf6", desc: "Initialize 3 founding cohort addresses",           tip: "Calls genesis_initialize() on the contract and assigns score=50 to 3 founding addresses with an expiry of 1.3M blocks (~30 days)." },
  { key: "sandbox",  label: "Sandbox Scenarios", color: "#f59e0b", desc: "Run 3 certification test scenarios",               tip: "Runs 3 automated test scenarios against the seller service: sequential health checks, concurrent requests, and 402 enforcement. Issues on-chain readiness certificate if all pass." },
  { key: "attack",   label: "Launch Attack",     color: "#f97316", desc: "Dispute bomber — fires against Seller-A",          tip: "Runs dispute_bomber.py which fires rapid dispute transactions against Seller-A. Demonstrates the dispute system catching bad behavior in real time on the Demo page." },
];

function StatusDot({ status }) {
  return <span className={`${styles.dot} ${styles[`dot_${status}`]}`} />;
}

export default function AdminPage() {
  const [services, setServices]   = useState([]);
  const [running, setRunning]     = useState([]);
  const [loading, setLoading]     = useState(false);
  const [taskBusy, setTaskBusy]   = useState({});

  const fetchServices = useCallback(async () => {
    setLoading(true);
    try {
      const [svcRes, runRes] = await Promise.all([
        fetch(`${MW}/api/admin/services`),
        fetch(`${MW}/api/admin/running`),
      ]);
      if (svcRes.ok) {
        const d = await svcRes.json();
        setServices(d.services || []);
      }
      if (runRes.ok) {
        const d = await runRes.json();
        setRunning(d.running || []);
      }
    } catch {
      // middleware unreachable
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchServices();
    const id = setInterval(fetchServices, 10_000);
    return () => clearInterval(id);
  }, [fetchServices]);

  async function runTask(key) {
    setTaskBusy(b => ({ ...b, [key]: true }));
    try {
      const res = await fetch(`${MW}/api/admin/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ task: key }),
      });
      const d = await res.json();
      if (!d.ok) console.warn("Task error:", d.error);
    } catch (err) {
      console.error(err);
    } finally {
      setTimeout(() => setTaskBusy(b => ({ ...b, [key]: false })), 3000);
    }
  }

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <h1 className={styles.title}>Control Panel</h1>
        <button className={styles.refreshBtn} onClick={fetchServices} disabled={loading}>
          {loading ? "Refreshing…" : "↻ Refresh"}
        </button>
      </div>

      {/* ── Services health ────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Services
          <InfoTip text="Pings each running service every 10 seconds. Green = responding. Red = process not started or crashed. Algod = Algorand testnet node connection." position="right" />
        </h2>
        <div className={styles.serviceGrid}>
          {services.length === 0 && (
            <p className={styles.empty}>No service data — is middleware running?</p>
          )}
          {services.map(svc => (
            <div key={svc.key} className={styles.serviceCard}>
              <StatusDot status={svc.status} />
              <div className={styles.serviceInfo}>
                <span className={styles.serviceLabel}>{svc.label}</span>
                <span className={styles.serviceDetail}>{svc.detail}</span>
              </div>
              <span className={`${styles.serviceStatus} ${styles[`status_${svc.status}`]}`}>
                {svc.status.toUpperCase()}
              </span>
            </div>
          ))}
        </div>
      </section>

      {/* ── Task actions ───────────────────────────────────────────────────── */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>
          Actions
          <InfoTip text="Each button launches a Python script in a background subprocess. Output streams to the terminal below via SSE. Scripts must be run in order: seed before verify." position="right" />
        </h2>
        {running.length > 0 && (
          <p className={styles.runningBanner}>
            Running: {running.join(", ")}
          </p>
        )}
        <div className={styles.taskGrid}>
          {TASKS.map(t => {
            const isRunning = running.includes(t.key);
            const isBusy    = taskBusy[t.key];
            return (
              <div key={t.key} className={styles.taskCard} style={{ borderTopColor: t.color }}>
                <div className={styles.taskInfo}>
                  <div className={styles.taskLabelRow}>
                    <span className={styles.taskLabel} style={{ color: t.color }}>{t.label}</span>
                    <InfoTip text={t.tip} position="top" />
                  </div>
                  <span className={styles.taskDesc}>{t.desc}</span>
                </div>
                <button
                  className={`${styles.runBtn} ${isRunning ? styles.runBtnActive : ""}`}
                  onClick={() => runTask(t.key)}
                  disabled={isRunning || isBusy}
                  style={{ "--accent": t.color }}
                >
                  {isRunning ? "Running…" : isBusy ? "Queued…" : "Run ▶"}
                </button>
              </div>
            );
          })}
        </div>
      </section>

      {/* ── Demo reset ─────────────────────────────────────────────────────── */}
      <DemoResetSection />

      {/* ── Live terminal ──────────────────────────────────────────────────── */}
      <section className={`${styles.section} ${styles.terminalSection}`}>
        <h2 className={styles.sectionTitle}>
          Live Output
          <InfoTip text="Streams all agent and script output in real time via SSE (Server-Sent Events). Line colors: green=success, red=error, amber=warning, orange=attacker, teal=score, blue=info." position="right" />
        </h2>
        <div className={styles.terminalWrap}>
          <TerminalPanel />
        </div>
      </section>
    </div>
  );
}
