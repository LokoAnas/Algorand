export const selectNetwork         = (s) => s.ui.network;
export const selectActiveAddress   = (s) => s.ui.activeAddress;
export const selectLiveFeedVisible = (s) => s.ui.liveFeedVisible;
export const selectPaymentMode     = (s) => s.ui.paymentMode || "usdc";
