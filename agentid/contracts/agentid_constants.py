"""AgentID protocol constants — all magic numbers in one place."""

# Score signal weights (must sum to 100)
WEIGHT_FINALITY = 25       # Signal 1: Settlement Finality Rate
WEIGHT_DIVERSITY = 20      # Signal 2: Counterparty Diversity
WEIGHT_DECAY = 20          # Signal 3: Time-Weighted Activity
WEIGHT_ENDORSEMENT = 20    # Signal 4: Stake-Weighted Endorsement
WEIGHT_DISPUTE = 10        # Signal 5: Dispute Ratio
# Signal 6 (cross-chain attestation, 5%) — Milestone 1

# Decay: blocks per "day" equivalent for scoring purposes
# Algorand TestNet ~3.6s/block → ~24000 blocks/day
# Using 1440 blocks ≈ 1 scoring "day" (more aggressive for demo visibility)
BLOCKS_PER_SCORING_DAY = 1440
# After DECAY_HALF_LIFE_DAYS scoring-days, time-weighted score halves
DECAY_HALF_LIFE_DAYS = 70

# Score cache validity: 100 blocks (~6 min on testnet)
STALENESS_WINDOW_BLOCKS = 100

# Tier thresholds (inclusive lower bound)
TIER_SCOUT = 0
TIER_RELIABLE = 40
TIER_TRUSTED = 65
TIER_VERIFIED = 80
TIER_ELITE = 95

# Dispute rules
DISPUTE_STAKE_MULTIPLIER = 2         # Rule A: stake = 2x transaction value
DISPUTE_WINDOW_BLOCKS = 57600        # ~24h at 1.5s/block (mainnet), ~6h testnet
DISPUTE_SLASH_PERCENT = 50           # 50% of stake slashed if dispute invalid
DISPUTE_PENALTY_POINTS = 15          # per active upheld dispute flag

# Genesis protocol
GENESIS_SCORE = 50
GENESIS_DECAY_BLOCKS = 200000        # ~70 days before genesis contribution negligible

# Endorsement rules
ENDORSEMENT_MIN_SCORE = 80           # must be Verified+ to endorse
ENDORSEMENT_MAX_MULTIPLIER = 20      # cap: +20% multiplier from mentoring
ENDORSEMENT_MAX_POINTS = 10          # cap: +10 absolute points from endorsements

# Scoring caps
MAX_SCORE = 100
MAX_DIVERSITY_COUNTERPARTIES = 100   # log scale caps here
MAX_ENDORSEMENT_SCORE = 100

# Settlement history
SETTLEMENT_PRUNE_BLOCKS = 525600    # ~365 days (mainnet), prune old records
MAX_SETTLEMENT_VOLUME = 1_000_000_000_000  # 1 trillion microunits cap for math safety

# xALGO / Folks Finance
# Source: @folks-finance/algorand-sdk v0.2.6 TestnetConsensusConfig
XALGO_APP_ID_TESTNET = 730430673     # consensus contract app ID
XALGO_APP_ID_MAINNET = 1134695678
XALGO_ASA_TESTNET    = 730430700     # xALGO token ASA ID (distinct from app ID)
XALGO_ASA_MAINNET    = 1134696561
XALGO_MIN_STAKE = 1_000_000          # 1 ALGO minimum stake (soft floor)

# ASA IDs
USDC_ASA_TESTNET = 10458941
USDC_ASA_MAINNET = 31566704
# Quantoz EURD (MiCA-regulated euro token).
# Testnet ASA: must be obtained from Quantoz at the hackathon.
# Mainnet ASA confirmed: https://www.quantoz.com/products/eurd
EURO_ASA_TESTNET = 0                 # set via EURO_ASA_ID_TESTNET env var
EURO_ASA_MAINNET = 1221682136        # EURD mainnet ASA ID

# Reputation Sandbox
SANDBOX_FULL_CERT_SCENARIOS = 3      # scenarios required for full certification

# Caution flag threshold
CAUTION_SCORE_THRESHOLD = 20
