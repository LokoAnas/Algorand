/**
 * Derive Algorand private keys from Pera (BIP-39 / ARC-0052) 24-word mnemonics.
 * Path: m'/44'/283'/0'/0/0
 * Run: node scripts/derive_hd_keys.mjs
 */
import { XHDWalletAPI, KeyContext, fromSeed } from "@algorandfoundation/xhd-wallet-api";
import * as bip39 from "bip39";
import { encodeAddress } from "algosdk";
import { readFileSync, writeFileSync } from "fs";
import { createInterface } from "readline";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");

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

async function deriveFromMnemonic(mnemonic) {
  const seed = bip39.mnemonicToSeedSync(mnemonic.trim());
  const rootKey = fromSeed(seed);
  const api = new XHDWalletAPI();
  // path m'/44'/283'/0'/0/0
  const pubKey = await api.keyGen(rootKey, KeyContext.Address, 0, 0, 0);
  const address = encodeAddress(pubKey);
  // Get the raw private key scalar (kl) — first 32 bytes of the extended private key
  const extPrivKey = await api.deriveKey(rootKey, [
    0x80000000 + 44,
    0x80000000 + 283,
    0x80000000 + 0,
    0,
    0,
  ], true);
  // extPrivKey is [kl(32)][kr(32)][chaincode(32)] = 96 bytes
  // algosdk private key format = kl(32) + pubkey(32) = 64 bytes
  const privateKeyBytes = Buffer.concat([
    Buffer.from(extPrivKey.slice(0, 32)),
    Buffer.from(pubKey),
  ]);
  const privateKeyB64 = privateKeyBytes.toString("base64");
  return { address, privateKeyB64 };
}

async function promptMnemonic(label, rl) {
  return new Promise((resolve) => {
    // Hide input by overriding output
    rl.question(`Enter ${label} 24-word mnemonic: `, (answer) => {
      resolve(answer.trim());
    });
  });
}

async function main() {
  const rl = createInterface({ input: process.stdin, output: process.stdout });

  console.log("\n=== AgentID — Derive HD Keys from BIP-39 Mnemonics ===\n");
  console.log("Words will be visible as you type. Run in a private terminal.\n");

  const sellerMn = await promptMnemonic("SELLER", rl);
  const { address: sellerAddr, privateKeyB64: sellerPk } = await deriveFromMnemonic(sellerMn);
  console.log(`  → Seller address: ${sellerAddr}`);

  const buyerMn = await promptMnemonic("BUYER", rl);
  const { address: buyerAddr, privateKeyB64: buyerPk } = await deriveFromMnemonic(buyerMn);
  console.log(`  → Buyer address: ${buyerAddr}`);

  rl.close();

  // Write seller
  const sellerEnv = join(ROOT, "agents", "seller", ".env");
  updateEnvKey(sellerEnv, "SELLER_PRIVATE_KEY", sellerPk);
  updateEnvKey(sellerEnv, "SELLER_ADDRESS", sellerAddr);

  // Also update middleware AVM_ADDRESS
  const middlewareEnv = join(ROOT, "middleware", ".env");
  updateEnvKey(middlewareEnv, "AVM_ADDRESS", sellerAddr);

  // Write buyer
  const buyerEnv = join(ROOT, "agents", "buyer", ".env");
  updateEnvKey(buyerEnv, "BUYER_PRIVATE_KEY", buyerPk);
  updateEnvKey(buyerEnv, "BUYER_ADDRESS", buyerAddr);

  console.log("\nDone. Now restart containers:");
  console.log("  docker compose up -d --build");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
