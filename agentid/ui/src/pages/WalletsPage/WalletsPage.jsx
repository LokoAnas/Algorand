import { useState, useEffect, useCallback } from "react";
import InfoTip from "../../components/shared/InfoTip/InfoTip";
import styles from "./WalletsPage.module.scss";

const MW = import.meta.env.VITE_MIDDLEWARE_URL || "http://localhost:8000";

const ROLE_COLORS = {
  "seller_a":  "#10b981",
  "seller_b":  "#ef4444",
  "buyer":     "#3b82f6",
  "genesis_1": "#8b5cf6",
  "genesis_2": "#8b5cf6",
  "genesis_3": "#8b5cf6",
};

function truncate(addr) {
  if (!addr) return "—";
  return `${addr.slice(0, 8)}…${addr.slice(-6)}`;
}

function AlgoBar({ balance }) {
  const pct = Math.min((balance / 20) * 100, 100);
  const color = balance < 1 ? "#ef4444" : balance < 5 ? "#f59e0b" : "#10b981";
  return (
    <div className={styles.algoBar}>
      <div className={styles.algoBarFill} style={{ width: `${pct}%`, background: color }} />
    </div>
  );
}

export default function WalletsPage() {
  const [wallets, setWallets]   = useState([]);
  const [loading, setLoading]   = useState(false);
  const [openDisp, setOpenDisp] = useState(null);

  const fetchWallets = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`${MW}/api/admin/wallets`);
      if (res.ok) {
        const d = await res.json();
        setWallets(d.wallets || []);
      }
    } catch {
      // middleware unreachable
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchWallets();
    const id = setInterval(fetchWallets, 30_000);
    return () => clearInterval(id);
  }, [fetchWallets]);

  async function openDispenser(key) {
    try {
      const res = await fetch(`${MW}/api/admin/wallets/${key}/dispenser_url`);
      const d = await res.json();
      if (d.ok && d.dispenser_url) {
        window.open(d.dispenser_url, "_blank", "noopener");
      }
    } catch {
      // ignore
    }
  }

  const totalFunded = wallets.filter(w => w.funded).length;

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>Wallet Dashboard</h1>
          <p className={styles.subtitle}>
            {totalFunded}/{wallets.length} wallets funded · refreshes every 30s
          </p>
        </div>
        <button className={styles.refreshBtn} onClick={fetchWallets} disabled={loading}>
          {loading ? "Loading…" : "↻ Refresh"}
        </button>
      </div>

      {wallets.length === 0 && !loading && (
        <div className={styles.emptyState}>
          <p>No wallet data. Is middleware running?</p>
          <p className={styles.emptyHint}>
            Run <code>make wallets</code> first to generate addresses.
          </p>
        </div>
      )}

      <div className={styles.grid}>
        {wallets.map(w => {
          const color  = ROLE_COLORS[w.key] || "#9ca3af";
          const funded = w.funded;
          const hasAddr = !!w.address;

          return (
            <div
              key={w.key}
              className={`${styles.card} ${!funded && hasAddr ? styles.cardLow : ""}`}
              style={{ borderTopColor: color }}
            >
              <div className={styles.cardHeader}>
                <span className={styles.roleLabel} style={{ color }}>{w.label}</span>
                <div className={styles.cardBadgeRow}>
                  <span className={`${styles.fundedBadge} ${funded ? styles.funded : styles.unfunded}`}>
                    {!hasAddr ? "NOT CONFIGURED" : funded ? "FUNDED" : "LOW"}
                  </span>
                  <InfoTip
                    text={funded ? "Balance ≥ 1 ALGO — sufficient for transactions." : hasAddr ? "Balance below 1 ALGO — fund before seeding or running the demo." : "Address not yet configured. Run 'make wallets' to generate."}
                    position="top"
                  />
                </div>
              </div>

              <div className={styles.addressRow}>
                <span className={styles.addressMono}>{truncate(w.address)}</span>
                {w.address && (
                  <a
                    href={`https://lora.algokit.io/testnet/account/${w.address}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles.explorerLink}
                  >
                    Lora ↗
                  </a>
                )}
              </div>

              <div className={styles.balanceRow}>
                <span className={styles.balanceNum}>
                  {w.address ? w.balance_algo.toFixed(4) : "—"}
                </span>
                <span className={styles.balanceUnit}>ALGO</span>
              </div>

              {w.address && (
                <div className={styles.barRow}>
                  <AlgoBar balance={w.balance_algo} />
                  <InfoTip text="Bar shows balance as a fraction of 20 ALGO. Green ≥5 ALGO, amber ≥1, red <1. Seed scripts require ≥5 ALGO." position="right" />
                </div>
              )}

              {w.error && (
                <p className={styles.errorMsg}>{w.error}</p>
              )}

              {w.address && (
                <div className={styles.fundRow}>
                  <button
                    className={styles.fundBtn}
                    onClick={() => openDispenser(w.key)}
                    title="Opens testnet dispenser in a new tab"
                  >
                    Fund from Dispenser ↗
                  </button>
                  <InfoTip text="Opens the Algorand TestNet faucet with this address pre-filled. Click 'Dispense' to receive 10 free ALGO. Not real money — testnet only." position="top" />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
