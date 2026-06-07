import { resolveTier } from "../../utils/tierResolver";

export const selectScore        = (state) => state.score.data;
export const selectScoreLoading = (state) => state.score.loading;
export const selectScoreError   = (state) => state.score.error;
export const selectScoreAddress = (state) => state.score.address;

export const selectTierInfo = (state) => {
  const data = state.score.data;
  if (!data) return null;
  const score = typeof data.score === "number" ? data.score : 0;
  return resolveTier(score);
};
