export const TIERS = [
  { index: 0, name: "Scout",    colour: "#9ca3af", minScore: 0,   maxScore: 39,  feeRate: 0.0030, canEndorse: false, requiresCert: false },
  { index: 1, name: "Reliable", colour: "#3b82f6", minScore: 40,  maxScore: 64,  feeRate: 0.0015, canEndorse: false, requiresCert: false },
  { index: 2, name: "Trusted",  colour: "#8b5cf6", minScore: 65,  maxScore: 79,  feeRate: 0.0010, canEndorse: false, requiresCert: false },
  { index: 3, name: "Verified", colour: "#14b8a6", minScore: 80,  maxScore: 94,  feeRate: 0.0005, canEndorse: true,  requiresCert: true  },
  { index: 4, name: "Elite",    colour: "#f59e0b", minScore: 95,  maxScore: 100, feeRate: 0.0005, canEndorse: true,  requiresCert: true  },
];

export function resolveTier(score) {
  for (let i = TIERS.length - 1; i >= 0; i--) {
    if (score >= TIERS[i].minScore) return TIERS[i];
  }
  return TIERS[0];
}

export function tierByName(name) {
  return TIERS.find(t => t.name === name) ?? TIERS[0];
}

export function tierByIndex(index) {
  return TIERS[index] ?? TIERS[0];
}

export function feeRateToBps(rate) {
  return Math.round(rate * 10_000);
}

export function formatFeeRate(rate) {
  return `${(rate * 100).toFixed(2)}%`;
}
