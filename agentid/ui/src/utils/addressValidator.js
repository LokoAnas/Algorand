const ALGORAND_ADDRESS_LENGTH = 58;
const BASE32_CHARS = /^[A-Z2-7]+$/;

export function isValidAlgorandAddress(address) {
  if (typeof address !== "string") return false;
  if (address.length !== ALGORAND_ADDRESS_LENGTH) return false;
  return BASE32_CHARS.test(address);
}

export function normalizeAddress(input) {
  return (input || "").trim().toUpperCase();
}
