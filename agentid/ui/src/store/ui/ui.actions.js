export const SET_NETWORK        = "ui/SET_NETWORK";
export const SET_ACTIVE_ADDRESS = "ui/SET_ACTIVE_ADDRESS";
export const TOGGLE_LIVE_FEED   = "ui/TOGGLE_LIVE_FEED";
export const SET_PAYMENT_MODE   = "ui/SET_PAYMENT_MODE";

export const setNetwork       = (network) => ({ type: SET_NETWORK, payload: network });
export const setActiveAddress = (address) => ({ type: SET_ACTIVE_ADDRESS, payload: address });
export const toggleLiveFeed   = ()        => ({ type: TOGGLE_LIVE_FEED });
export const setPaymentMode   = (mode)    => ({ type: SET_PAYMENT_MODE, payload: mode });
