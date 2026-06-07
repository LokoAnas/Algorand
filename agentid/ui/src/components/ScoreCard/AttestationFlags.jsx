import styles from "./AttestationFlags.module.scss";

export default function AttestationFlags({ attestations = {}, genesis = null }) {
  const euroAttested     = attestations?.euro_attested      ?? false;
  const sandboxCertified = attestations?.sandbox_certified   ?? false;
  const scenariosPassed  = attestations?.scenarios_passed    ?? 0;
  const genesisFlag      = attestations?.genesis             ?? genesis;
  const expiryBlock      = attestations?.genesis_expiry_block;

  return (
    <div className={styles.root}>
      {/* EURO — elevated gold pill when active */}
      {euroAttested ? (
        <div className={styles.euroPill}>
          <span className={styles.euroDot} />
          <span className={styles.euroLabel}>EURO Regulated</span>
          <span className={styles.euroPartner}>· Quantos ✓</span>
        </div>
      ) : (
        <InlineFlag label="EURO attested" value="not set" dim />
      )}

      {/* Sandbox */}
      {sandboxCertified ? (
        <div className={styles.sandboxPill}>
          <span className={styles.sandboxDot} />
          <span className={styles.sandboxLabel}>Sandbox Certified</span>
          <span className={styles.sandboxSub}>· {scenariosPassed}/3 scenarios</span>
        </div>
      ) : (
        <InlineFlag label="Sandbox cert" value="not certified" dim />
      )}

      {/* Genesis */}
      {genesisFlag && (
        <div className={styles.genesis}>
          <span className={styles.genesisDot} />
          <span className={styles.genesisLabel}>
            Genesis Score: 50
            {expiryBlock ? ` — expires block #${expiryBlock.toLocaleString()}` : ""}
          </span>
        </div>
      )}
    </div>
  );
}

function InlineFlag({ label, value, dim }) {
  return (
    <div className={styles.inlineFlag}>
      <span className={styles.inlineFlagLabel}>{label}</span>
      <span className={`${styles.inlineFlagValue} ${dim ? styles.dim : ""}`}>{value}</span>
    </div>
  );
}
