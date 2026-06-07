const NETWORK = import.meta.env.VITE_NETWORK || "testnet";
const LORA_BASE = `https://lora.algokit.io/${NETWORK}`;

export function accountUrl(address) {
  return `${LORA_BASE}/account/${address}`;
}

export function transactionUrl(txid) {
  return `${LORA_BASE}/transaction/${txid}`;
}

export function applicationUrl(appId) {
  return `${LORA_BASE}/application/${appId}`;
}

export function groupUrl(groupId) {
  return `${LORA_BASE}/group/${groupId}`;
}
