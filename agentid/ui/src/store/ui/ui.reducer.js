import { SET_NETWORK, SET_ACTIVE_ADDRESS, TOGGLE_LIVE_FEED, SET_PAYMENT_MODE } from "./ui.actions";

const _STORAGE_KEY = "agentid_payment_mode";

function loadPaymentMode() {
  try {
    const v = localStorage.getItem(_STORAGE_KEY);
    if (v === "eurd" || v === "usdc") return v;
  } catch { /* */ }
  return "usdc";
}

const initial = {
  network:         import.meta.env.VITE_NETWORK || "testnet",
  activeAddress:   null,
  liveFeedVisible: true,
  paymentMode:     loadPaymentMode(),
};

export default function uiReducer(state = initial, action) {
  switch (action.type) {
    case SET_NETWORK:        return { ...state, network: action.payload };
    case SET_ACTIVE_ADDRESS: return { ...state, activeAddress: action.payload };
    case TOGGLE_LIVE_FEED:   return { ...state, liveFeedVisible: !state.liveFeedVisible };
    case SET_PAYMENT_MODE: {
      try { localStorage.setItem(_STORAGE_KEY, action.payload); } catch { /* */ }
      return { ...state, paymentMode: action.payload };
    }
    default:                 return state;
  }
}
