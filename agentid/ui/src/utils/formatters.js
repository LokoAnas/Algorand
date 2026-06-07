export function formatAlgo(microAlgo) {
  if (!microAlgo) return "0 ALGO";
  return `${(microAlgo / 1_000_000).toLocaleString(undefined, { maximumFractionDigits: 2 })} ALGO`;
}

export function formatScore(score) {
  if (score == null) return "—";
  return Math.round(score).toString();
}

export function formatAddress(address, chars = 6) {
  if (!address || address.length < chars * 2) return address || "";
  return `${address.slice(0, chars)}...${address.slice(-chars)}`;
}

export function formatBlock(block) {
  if (!block) return "—";
  return `#${block.toLocaleString()}`;
}

export function formatCount(n) {
  if (n == null) return "0";
  return n.toLocaleString();
}

export function formatPct(value, decimals = 1) {
  if (value == null) return "0%";
  return `${(value * 100).toFixed(decimals)}%`;
}

export function formatFeeRate(rate) {
  if (rate == null) return "0%";
  return `${(rate * 100).toFixed(2)}%`;
}

export function formatTimestamp(blockOrTs) {
  if (!blockOrTs) return "—";
  // Simple block-based estimate: ~3.6s per block on Algorand
  return `block ${blockOrTs.toLocaleString()}`;
}
