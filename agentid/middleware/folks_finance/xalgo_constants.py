"""Folks Finance xALGO protocol constants.

Testnet values from @folks-finance/algorand-sdk v0.2.6:
  TestnetConsensusConfig.consensusAppId = 730430673
  TestnetConsensusConfig.xAlgoId       = 730430700
"""

# Consensus smart contract app IDs
XALGO_APP_ID_TESTNET = 730430673
XALGO_APP_ID_MAINNET = 1134695678

# xALGO ASA IDs (the liquid staking token)
XALGO_ASA_TESTNET = 730430700
XALGO_ASA_MAINNET = 1134696561

# Combined stake+deposit helper app
XALGO_STAKE_DEPOSIT_APP_TESTNET = 731190793
XALGO_STAKE_DEPOSIT_APP_MAINNET = 2633147490

# Minimum stake (no enforced minimum in SDK; 1 ALGO is a safe floor)
XALGO_MIN_STAKE_ALGO = 1_000_000  # 1 ALGO in microALGO

# Delayed stake lock period
XALGO_DELAY_ROUNDS = 320

# Protocol fee (10% of rewards, stored at 4 d.p.)
XALGO_PROTOCOL_FEE_4DP = 1000

# ABI method names (from Folks Finance consensus contract)
METHOD_IMMEDIATE_MINT = "immediate_mint"
METHOD_DELAYED_MINT = "delayed_mint"
METHOD_CLAIM_DELAYED_MINT = "claim_delayed_mint"
METHOD_BURN = "burn"
METHOD_GET_XALGO_RATE = "get_xalgo_rate"

# Fallback APY — used only when on-chain query fails
XALGO_ESTIMATED_APY_PCT = 4.5
