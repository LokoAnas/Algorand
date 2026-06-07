import { BrowserRouter, Routes, Route, NavLink, useLocation } from "react-router-dom";
import PaymentModeSelector from "./components/shared/PaymentModeSelector/PaymentModeSelector";
import DashboardPage      from "./pages/DashboardPage/DashboardPage";
import ReputationCardPage from "./pages/ReputationCardPage/ReputationCardPage";
import DemoPage           from "./pages/DemoPage/DemoPage";
import AdminPage          from "./pages/AdminPage/AdminPage";
import WalletsPage        from "./pages/WalletsPage/WalletsPage";
import VerifyPage         from "./pages/VerifyPage/VerifyPage";
import SeedPage           from "./pages/SeedPage/SeedPage";
import StakePage          from "./pages/StakePage/StakePage";
import ContractPage       from "./pages/ContractPage/ContractPage";
import SetupPage          from "./pages/SetupPage/SetupPage";
import ResetPage          from "./pages/ResetPage/ResetPage";
import BuyerPage          from "./pages/BuyerPage/BuyerPage";
import DisputesPage       from "./pages/DisputesPage/DisputesPage";
import ApiPlaygroundPage  from "./pages/ApiPlaygroundPage/ApiPlaygroundPage";
import BazaarPage         from "./pages/BazaarPage/BazaarPage";
import GenesisPage        from "./pages/GenesisPage/GenesisPage";
import LogsPage           from "./pages/LogsPage/LogsPage";
import PreflightPage      from "./pages/PreflightPage/PreflightPage";
import X402HistoryPage    from "./pages/X402HistoryPage/X402HistoryPage";
import NotFoundPage       from "./pages/NotFoundPage/NotFoundPage";
import styles from "./App.module.scss";

const NAV_LINKS = [
  { to: "/",         label: "Dashboard" },
  { to: "/lookup",   label: "Lookup"    },
  { to: "/demo",     label: "Demo"      },
  { to: "/admin",    label: "Control"   },
  { to: "/wallets",  label: "Wallets"   },
  { to: "/verify",   label: "Verify"    },
  { to: "/seed",     label: "Seed"      },
  { to: "/stake",    label: "xALGO"     },
  { to: "/contract", label: "Contract"  },
  { to: "/setup",    label: "Setup"     },
  { to: "/reset",    label: "Reset"     },
  { to: "/buyer",    label: "Buyer"     },
  { to: "/disputes", label: "Disputes"  },
  { to: "/api",      label: "API"       },
  { to: "/bazaar",   label: "Bazaar"    },
  { to: "/genesis",  label: "Genesis"   },
  { to: "/logs",      label: "Logs"      },
  { to: "/preflight", label: "Preflight" },
  { to: "/x402",      label: "x402"      },
];

function AppContent() {
  const location = useLocation();
  const isDemo   = location.pathname === "/demo";

  return (
    <>
      {!isDemo && (
        <nav className={styles.nav}>
          <div className={styles.navBrand}>
            <img src="/basma-logo.svg" alt="BASMA" className={styles.navLogo} />
            <span className={styles.navAgentId}>AgentID</span>
          </div>
          <div className={styles.navDivider} />
          {NAV_LINKS.map(({ to, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) => isActive ? styles.active : styles.link}
            >
              {label}
            </NavLink>
          ))}
          <div className={styles.navSpacer} />
          <PaymentModeSelector />
        </nav>
      )}
      <main className={isDemo ? styles.mainDemo : styles.main}>
        <Routes>
          <Route path="/"         element={<DashboardPage />} />
          <Route path="/lookup"   element={<ReputationCardPage />} />
          <Route path="/demo"     element={<DemoPage />} />
          <Route path="/admin"    element={<AdminPage />} />
          <Route path="/wallets"  element={<WalletsPage />} />
          <Route path="/verify"   element={<VerifyPage />} />
          <Route path="/seed"     element={<SeedPage />} />
          <Route path="/stake"    element={<StakePage />} />
          <Route path="/contract"  element={<ContractPage />} />
          <Route path="/setup"     element={<SetupPage />} />
          <Route path="/reset"     element={<ResetPage />} />
          <Route path="/buyer"     element={<BuyerPage />} />
          <Route path="/disputes"  element={<DisputesPage />} />
          <Route path="/api"       element={<ApiPlaygroundPage />} />
          <Route path="/bazaar"    element={<BazaarPage />} />
          <Route path="/genesis"   element={<GenesisPage />} />
          <Route path="/logs"       element={<LogsPage />} />
          <Route path="/preflight"  element={<PreflightPage />} />
          <Route path="/x402"       element={<X402HistoryPage />} />
          <Route path="*"           element={<NotFoundPage />} />
        </Routes>
      </main>
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}
