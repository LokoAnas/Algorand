import { useState, useEffect, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./SetupPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

// Frontend env vars to check (VITE_*)
const FRONTEND_GROUPS = [
  {
    name: "Frontend — Algorand",
    vars: [
      { key: "VITE_ALGOD_URL",     label: "Algod URL",         required: true,  tip: "Algorand node URL for direct on-chain reads from the browser." },
      { key: "VITE_APP_ID",        label: "App ID",            required: true,  tip: "Deployed AgentID contract ID. Same as CONTRACT_APP_ID. Used for direct box reads fallback." },
      { key: "VITE_CONTRACT_APP_ID", label: "Contract App ID", required: true,  tip: "Same as VITE_APP_ID — used by the Lora panel and contract inspector." },
      { key: "VITE_NETWORK",       label: "Network",           required: false, tip: "testnet or mainnet. Controls explorer URLs." },
      { key: "VITE_MIDDLEWARE_URL", label: "Middleware URL",   required: true,  tip: "URL of the running FastAPI middleware. Default: http://localhost:8000." },
    ],
  },
  {
    name: "Frontend — Demo Addresses",
    vars: [
      { key: "VITE_SELLER_A_ADDRESS", label: "Seller-A Address", required: true,  tip: "Seller-A wallet address shown in Demo Panel D and Score Verifier." },
      { key: "VITE_SELLER_B_ADDRESS", label: "Seller-B Address", required: true,  tip: "Seller-B wallet address shown in Agent Comparison panel." },
      { key: "VITE_GENESIS_ADDRESS_3", label: "Genesis-3 Address", required: false, tip: "Third genesis cohort address. Optional for demo." },
    ],
  },
];

function VarRow({ label, envKey, required, tip, value, isSet }) {
  return (
    <div className={`${styles.varRow} ${!isSet && required ? styles.varRowMissing : ""}`}>
      <div className={styles.varLeft}>
        <span className={styles.varLabel}>{label}</span>
        <span className={styles.varKey}>{envKey}</span>
      </div>
      <div className={styles.varRight}>
        {tip && <InfoTip text={tip} position="left" />}
        {required && <span className={styles.requiredBadge}>required</span>}
        <span className={`${styles.varStatus} ${isSet ? styles.varSet : styles.varMissing}`}>
          {isSet ? (value || "set") : "missing"}
        </span>
      </div>
    </div>
  );
}

export default function SetupPage() {
  const [backendData, setBackendData] = useState(null);
  const [loading, setLoading]         = useState(false);
  const [error, setError]             = useState(null);

  // Build frontend groups with runtime values
  const frontendGroups = FRONTEND_GROUPS.map(g => ({
    ...g,
    vars: g.vars.map(v => {
      const val  = import.meta.env[v.key] || "";
      const isSet = bool_set(val);
      return { ...v, value: isSet ? preview(val) : "", isSet };
    }),
  }));

  const fetchBackend = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${MW}/api/admin/setup`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setBackendData(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchBackend(); }, [fetchBackend]);

  const frontendAllSet = frontendGroups.every(g => g.vars.filter(v => v.required).every(v => v.isSet));
  const backendAllSet  = backendData?.all_required_set ?? null;
  const readyForDemo   = frontendAllSet && backendAllSet === true;

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Environment Checker</h1>
          <p className={styles.subtitle}>
            Verify all required config is in place before seeding or running the demo.
          </p>
        </div>
        <div className={styles.headerRight}>
          <button className={styles.refreshBtn} onClick={fetchBackend} disabled={loading}>
            {loading ? "Loading…" : "↻ Refresh"}
          </button>
        </div>
      </div>

      {/* ── Overall status ───────────────────────────────────────────────────── */}
      <div className={`${styles.overallBanner} ${readyForDemo ? styles.bannerReady : styles.bannerNotReady}`}>
        <span className={`${styles.bannerDot} ${readyForDemo ? styles.dotGreen : styles.dotRed}`} />
        <div>
          <strong>{readyForDemo ? "Ready for demo" : "Setup incomplete"}</strong>
          <span className={styles.bannerSub}>
            {readyForDemo
              ? "All required env vars are configured."
              : "Fill in the missing vars below, then restart middleware and refresh this page."}
          </span>
        </div>
        <InfoTip
          text="'Ready for demo' means every required field is non-empty and non-zero. Optional fields (yellow) won't block the demo but may limit functionality."
          position="left"
        />
      </div>

      {error && <div className={styles.errorBanner}>⚠ Could not reach middleware: {error}</div>}

      {/* ── Frontend groups ──────────────────────────────────────────────────── */}
      {frontendGroups.map(group => {
        const missing = group.vars.filter(v => v.required && !v.isSet).length;
        return (
          <section key={group.name} className={styles.section}>
            <div className={styles.sectionHeader}>
              <h2 className={styles.sectionTitle}>
                {group.name}
                <InfoTip text="These variables are set in ui/.env and read at build time by Vite. Edit the file and restart the dev server to pick up changes." position="right" />
              </h2>
              {missing > 0
                ? <span className={styles.badgeMissing}>{missing} missing</span>
                : <span className={styles.badgeOk}>✓ complete</span>
              }
            </div>
            <div className={styles.varList}>
              {group.vars.map(v => (
                <VarRow key={v.key} envKey={v.key} {...v} />
              ))}
            </div>
          </section>
        );
      })}

      {/* ── Backend groups ───────────────────────────────────────────────────── */}
      {backendData?.groups?.map(group => {
        const missing = group.vars.filter(v => v.required && !v.set).length;
        return (
          <section key={group.name} className={styles.section}>
            <div className={styles.sectionHeader}>
              <h2 className={styles.sectionTitle}>
                Backend — {group.name}
                <InfoTip text="These variables are set in middleware/.env or the root .env file. Restart the middleware after editing." position="right" />
              </h2>
              {missing > 0
                ? <span className={styles.badgeMissing}>{missing} missing</span>
                : <span className={styles.badgeOk}>✓ complete</span>
              }
            </div>
            <div className={styles.varList}>
              {group.vars.map(v => (
                <VarRow
                  key={v.key}
                  envKey={v.key}
                  label={v.label}
                  required={v.required}
                  tip={v.tip}
                  value={v.preview}
                  isSet={v.set}
                />
              ))}
            </div>
          </section>
        );
      })}

      {/* ── Next steps ───────────────────────────────────────────────────────── */}
      <section className={styles.nextSteps}>
        <h2 className={styles.sectionTitle}>Setup Order</h2>
        {[
          { step: 1, cmd: "make install",  desc: "Create all Python virtual environments" },
          { step: 2, cmd: "make compile",  desc: "Compile Algorand Python contract → TEAL + ARC artifacts" },
          { step: 3, cmd: "make wallets",  desc: "Generate 6 testnet wallets and fund from dispenser" },
          { step: 4, cmd: "make deploy",   desc: "Deploy contract — writes CONTRACT_APP_ID to .env files" },
          { step: 5, cmd: "Fill .env",     desc: "Add EURO_ASA_ID_TESTNET (from Quantoz), XALGO_APP_ID/ASA defaults auto-filled, AWS keys" },
          { step: 6, cmd: "make seed",     desc: "Seed all demo agents with real testnet history" },
          { step: 7, cmd: "make verify",   desc: "Confirm scores are in expected demo ranges" },
        ].map(({ step, cmd, desc }) => (
          <div key={step} className={styles.stepRow}>
            <span className={styles.stepNum}>{step}</span>
            <code className={styles.stepCmd}>{cmd}</code>
            <span className={styles.stepDesc}>{desc}</span>
          </div>
        ))}
      </section>
    </div>
  );
}

function bool_set(val) {
  return Boolean(val && val !== "0" && val !== "");
}

function preview(val) {
  if (!val || val.length <= 6) return val ? "(set)" : "";
  return `${val.slice(0, 5)}…`;
}
