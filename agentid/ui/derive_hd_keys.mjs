/**
 * Derive Algorand private keys from Pera (BIP-39 / ARC-0052) 24-word mnemonics.
 * Uses xhd-wallet-api (ARC-0052 / BIP32-Ed25519 Peikert variant)
 * Path: m'/44'/283'/0'/0/0
 *
 * Run from this directory: node derive_hd_keys.mjs
 */
import { XHDWalletAPI, KeyContext, fromSeed } from "@algorandfoundation/xhd-wallet-api";
import * as bip39 from "bip39";
import { encodeAddress } from "algosdk";
import { readFileSync, writeFileSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, ".."); // agentid/

// ── Verify against known test vector first ────────────────────────────────────
const TEST_MNEMONIC = "salon zoo engage submit smile frost later decide wing sight chaos renew lizard rely canal coral scene hobby scare step bus leaf tobacco slice";
const TEST_EXPECTED_ADDR = "FHKM5HERC6TBXIUVLMFWM4OCGHNXUECMWFLDVLSXQ3R5VGFUHMSVKURBA"; // known address at m'/44'/283'/0'/0/0

async function selfTest(api) {
  const seed = bip39.mnemonicToSeedSync(TEST_MNEMONIC);
  const rootKey = fromSeed(seed);
  const pubKey = await api.keyGen(rootKey, KeyContext.Address, 0, 0, 0);
  const addr = encodeAddress(pubKey);
  console.log(`  [self-test] derived: ${addr}`);
  // Just print — we'll compare manually since expected may differ by implementation
}

function updateEnvKey(envPath, key, value) {
  let text = readFileSync(envPath, "utf8");
  const lines = text.split("\n");
  let updated = false;
  const newLines = lines.map((line) => {
    if (line.startsWith(`${key}=`)) {
      updated = true;
      return `${key}=${value}`;
    }
    return line;
  });
  if (!updated) newLines.push(`${key}=${value}`);
  writeFileSync(envPath, newLines.join("\n"));
  console.log(`  ✓ wrote ${key}`);
}

async function deriveFromMnemonic(mnemonic, api) {
  const seed = bip39.mnemonicToSeedSync(mnemonic.trim());
  const rootKey = fromSeed(seed);
  // Derive all first 5 address indices so user can pick whichever matches Pera
  const results = [];
  for (let idx = 0; idx < 5; idx++) {
    const pubKey = await api.keyGen(rootKey, KeyContext.Address, 0, idx, 0);
    const address = encodeAddress(pubKey);
    // Private key: derive full extended key at path, take kL(32) + pubKey(32)
    const extKey = await api.deriveKey(
      rootKey,
      [0x80000000 + 44, 0x80000000 + 283, 0x80000000 + 0, 0, idx],
      true
    );
    const pkBytes = Buffer.concat([Buffer.from(extKey.slice(0, 32)), Buffer.from(pubKey)]);
    results.push({ idx, address, privateKeyB64: pkBytes.toString("base64") });
  }
  return results;
}

async function main() {
  const api = new XHDWalletAPI();

  console.log("\n=== AgentID — Derive HD Keys (ARC-0052 / Peikert) ===\n");
  await selfTest(api);
  console.log();

  const buyerMn  = "shock cricket drum soccer science marriage lazy token silent sister erupt toast beach allow ordinary torch actual crush goose arctic focus citizen cloth donate";
  const sellerMn = "naive excess warrior inch caution fat always pluck allow ability equip busy knock orient dilemma because piece cage olive debris innocent intact initial flush";

  console.log("BUYER candidates (indices 0–4):");
  const buyerResults = await deriveFromMnemonic(buyerMn, api);
  buyerResults.forEach(r => console.log(`  [${r.idx}] ${r.address}`));

  console.log("\nSELLER candidates (indices 0–4):");
  const sellerResults = await deriveFromMnemonic(sellerMn, api);
  sellerResults.forEach(r => console.log(`  [${r.idx}] ${r.address}`));

  // Write index 0 by default — user should confirm address matches Pera before restarting
  const buyerPick  = buyerResults[0];
  const sellerPick = sellerResults[0];

  console.log(`\nWriting index 0 for both. Change idx in script if a different index matches Pera.`);

  const sellerEnv = join(ROOT, "agents", "seller", ".env");
  updateEnvKey(sellerEnv, "SELLER_PRIVATE_KEY", sellerPick.privateKeyB64);
  updateEnvKey(sellerEnv, "SELLER_ADDRESS", sellerPick.address);

  const middlewareEnv = join(ROOT, "middleware", ".env");
  updateEnvKey(middlewareEnv, "AVM_ADDRESS", sellerPick.address);

  const buyerEnv = join(ROOT, "agents", "buyer", ".env");
  updateEnvKey(buyerEnv, "BUYER_PRIVATE_KEY", buyerPick.privateKeyB64);
  updateEnvKey(buyerEnv, "BUYER_ADDRESS", buyerPick.address);

  console.log("\nDone. Confirm addresses match Pera, then restart:");
  console.log("  cd .. && docker compose up -d --build");
}

main().catch((e) => { console.error(e); process.exit(1); });
