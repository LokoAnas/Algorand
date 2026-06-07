"""
AgentID — Proof-of-Excellence Protocol
ARC-4 smart contract for on-chain AI agent trust and reputation.

Signals (all computed on-chain, no oracle):
  1. Settlement Finality Rate (25%)
  2. Counterparty Diversity Index (20%)
  3. Time-Weighted Activity (20%)
  4. Stake-Weighted Endorsement (20%)
  5. Dispute Ratio (10%)

Storage:
  - agents: BoxMap[Address, AgentRecord]   — per-agent state
  - disputes: BoxMap[Bytes, DisputeRecord] — dispute records
  - endorsements: BoxMap[Bytes, EndorsementRecord]
  - counterparties: BoxMap[Bytes, UInt64]  — unique counterparty sentinel
"""

from algopy import (
    ARC4Contract,
    Account,
    Application,
    BoxMap,
    Bytes,
    Global,
    GlobalState,
    String,
    Txn,
    UInt64,
    arc4,
    itxn,
    op,
    subroutine,
)

from agentid_constants import (
    BLOCKS_PER_SCORING_DAY,
    CAUTION_SCORE_THRESHOLD,
    DECAY_HALF_LIFE_DAYS,
    DISPUTE_PENALTY_POINTS,
    DISPUTE_SLASH_PERCENT,
    DISPUTE_STAKE_MULTIPLIER,
    DISPUTE_WINDOW_BLOCKS,
    ENDORSEMENT_MAX_POINTS,
    ENDORSEMENT_MIN_SCORE,
    GENESIS_DECAY_BLOCKS,
    GENESIS_SCORE,
    MAX_DIVERSITY_COUNTERPARTIES,
    MAX_SCORE,
    SANDBOX_FULL_CERT_SCENARIOS,
    STALENESS_WINDOW_BLOCKS,
    TIER_ELITE,
    TIER_RELIABLE,
    TIER_SCOUT,
    TIER_TRUSTED,
    TIER_VERIFIED,
    WEIGHT_DECAY,
    WEIGHT_DISPUTE,
    WEIGHT_DIVERSITY,
    WEIGHT_ENDORSEMENT,
    WEIGHT_FINALITY,
    XALGO_APP_ID_TESTNET,
)
from agentid_types import (
    AgentRecord,
    DisputeRecord,
    EndorsementRecord,
    ScoreResult,
)


class AgentIDContract(ARC4Contract):
    """
    AgentID Proof-of-Excellence Protocol.
    Stores on-chain reputation for AI agents transacting via x402.
    """

    def __init__(self) -> None:
        # Global metadata
        self.admin: GlobalState[Account] = GlobalState(Account)
        self.euro_oracle: GlobalState[Account] = GlobalState(Account)
        self.sandbox_authority: GlobalState[Account] = GlobalState(Account)
        self.dispute_counter: GlobalState[UInt64] = GlobalState(UInt64(0))
        self.total_agents: GlobalState[UInt64] = GlobalState(UInt64(0))

        # Per-agent main record
        self.agents: BoxMap[Account, AgentRecord] = BoxMap(
            Account, AgentRecord, key_prefix=b"ag_"
        )

        # Dispute records: key = 8-byte dispute ID
        self.disputes: BoxMap[Bytes, DisputeRecord] = BoxMap(
            Bytes, DisputeRecord, key_prefix=b"dp_"
        )

        # Endorsement records: key = 64-byte (endorser_addr + endorsee_addr raw bytes)
        # key_prefix=b"" because 3-byte prefix + 64-byte key = 67 > AVM 64-byte limit
        self.endorsements: BoxMap[Bytes, EndorsementRecord] = BoxMap(
            Bytes, EndorsementRecord, key_prefix=b""
        )

        # Unique counterparty sentinel: key = 64-byte (agent_addr + counterparty_addr)
        # key_prefix=b"" because 3-byte prefix + 64-byte key = 67 > AVM 64-byte limit
        self.counterparties: BoxMap[Bytes, UInt64] = BoxMap(
            Bytes, UInt64, key_prefix=b""
        )

    # =========================================================================
    # Bootstrap
    # =========================================================================

    @arc4.abimethod(allow_actions=["NoOp"], create="require")
    def bootstrap(
        self,
        euro_oracle: arc4.Address,
        sandbox_authority: arc4.Address,
    ) -> None:
        """Deploy and initialise the contract. Caller becomes admin."""
        self.admin.value = Txn.sender
        self.euro_oracle.value = Account(euro_oracle.bytes)
        self.sandbox_authority.value = Account(sandbox_authority.bytes)
        self.dispute_counter.value = UInt64(0)
        self.total_agents.value = UInt64(0)

    # =========================================================================
    # Agent Registration
    # =========================================================================

    @arc4.abimethod
    def register_agent(
        self,
        did: arc4.String,
    ) -> None:
        """Register the calling account as an AgentID participant."""
        assert not self.agents.maybe(Txn.sender)[1], "already registered"

        record = AgentRecord(
            did=did,
            settlement_count=arc4.UInt64(0),
            confirmed_settlements=arc4.UInt64(0),
            total_volume=arc4.UInt64(0),
            unique_counterparty_count=arc4.UInt64(0),
            time_weighted_volume=arc4.UInt64(0),
            last_update_block=arc4.UInt64(Global.round),
            stake_algo=arc4.UInt64(0),
            xalgo_balance=arc4.UInt64(0),
            endorsement_score=arc4.UInt64(0),
            dispute_count=arc4.UInt64(0),
            dispute_volume=arc4.UInt64(0),
            pending_dispute_stake=arc4.UInt64(0),
            sandbox_scenarios_passed=arc4.UInt64(0),
            sandbox_certified=arc4.Bool(False),
            euro_attested=arc4.Bool(False),
            genesis_score=arc4.UInt64(0),
            genesis_expiry_block=arc4.UInt64(0),
            cached_score=arc4.UInt64(0),
            score_cached_at_block=arc4.UInt64(0),
            is_registered=arc4.Bool(True),
            caution_flag=arc4.Bool(False),
            created_at_block=arc4.UInt64(Global.round),
        )
        self.agents[Txn.sender] = record.copy()
        self.total_agents.value = self.total_agents.value + UInt64(1)

    # =========================================================================
    # Settlement Recording (called atomically with the x402 payment tx)
    # =========================================================================

    @arc4.abimethod
    def record_settlement(
        self,
        amount: arc4.UInt64,
        asset_id: arc4.UInt64,
        counterparty: arc4.Address,
        settled: arc4.Bool,
    ) -> None:
        """
        Record the outcome of an x402 settlement for the calling agent.
        Must be submitted as part of an atomic group where tx[group_index-1]
        is the payment (ALGO Payment or ASA Transfer) to the receiver.
        """
        agent = Txn.sender
        assert self.agents.maybe(agent)[1], "agent not registered"
        record = self.agents.maybe(agent)[0].copy()

        blocks_elapsed = Global.round - record.last_update_block.native

        # Decay existing time-weighted volume and add new settlement
        record.time_weighted_volume = arc4.UInt64(
            self._apply_decay(record.time_weighted_volume.native, blocks_elapsed)
        )

        if settled.native:
            record.confirmed_settlements = arc4.UInt64(
                record.confirmed_settlements.native + 1
            )
            # Scale amount by 1000 for time-weighted volume precision
            record.time_weighted_volume = arc4.UInt64(
                record.time_weighted_volume.native + amount.native * 1000
            )
            record.total_volume = arc4.UInt64(
                record.total_volume.native + amount.native
            )

            # Track unique counterparties
            cp_key = self._counterparty_key(agent, Account(counterparty.bytes))
            _cval, seen = self.counterparties.maybe(cp_key)
            if not seen:
                self.counterparties[cp_key] = UInt64(1)
                record.unique_counterparty_count = arc4.UInt64(
                    record.unique_counterparty_count.native + 1
                )

        record.settlement_count = arc4.UInt64(record.settlement_count.native + 1)
        record.last_update_block = arc4.UInt64(Global.round)

        # Invalidate cached score
        record.score_cached_at_block = arc4.UInt64(0)

        self.agents[agent] = record.copy()

    # =========================================================================
    # Score Reading (lazy checkpoint with staleness window)
    # =========================================================================

    @arc4.abimethod(readonly=True)
    def read_score(self, agent: arc4.Address) -> ScoreResult:
        """
        Return the agent's current score.
        Returns cached value if fresh (< STALENESS_WINDOW_BLOCKS old),
        otherwise recomputes all 5 signals and writes a new cache entry.
        """
        agent_account = Account(agent.bytes)
        assert self.agents.maybe(agent_account)[1], "agent not registered"
        record = self.agents.maybe(agent_account)[0].copy()
        current_block = Global.round
        cache_age = current_block - record.score_cached_at_block.native

        if cache_age <= UInt64(STALENESS_WINDOW_BLOCKS) and record.score_cached_at_block.native > 0:
            return self._build_score_result(record, is_cached=True)

        # Full recomputation
        (
            final_score,
            s1, s2, s3, s4, s5,
        ) = self._compute_score(record, current_block)

        # Write fresh cache (only possible if NOT readonly — this branch is unreachable
        # in readonly calls, but compiles fine; callers use non-readonly to refresh)
        record.cached_score = arc4.UInt64(final_score)
        record.score_cached_at_block = arc4.UInt64(current_block)
        record.caution_flag = arc4.Bool(final_score < UInt64(CAUTION_SCORE_THRESHOLD))

        self.agents[agent_account] = record.copy()

        return self._build_score_result(record, is_cached=False)

    @arc4.abimethod
    def refresh_score(self, agent: arc4.Address) -> ScoreResult:
        """
        Force-recompute and cache the score for any agent.
        Non-readonly so the cache write persists on-chain.
        Called by the middleware when the cached score is stale.
        """
        agent_account = Account(agent.bytes)
        assert self.agents.maybe(agent_account)[1], "agent not registered"
        record = self.agents.maybe(agent_account)[0].copy()
        current_block = Global.round

        (
            final_score,
            s1, s2, s3, s4, s5,
        ) = self._compute_score(record, current_block)

        record.cached_score = arc4.UInt64(final_score)
        record.score_cached_at_block = arc4.UInt64(current_block)
        record.caution_flag = arc4.Bool(final_score < UInt64(CAUTION_SCORE_THRESHOLD))

        self.agents[agent_account] = record.copy()
        return self._build_score_result(record, is_cached=False)

    # =========================================================================
    # Staking — Folks Finance xALGO integration
    # =========================================================================

    @arc4.abimethod
    def stake_on_agent(self) -> None:
        """
        Stake ALGO for the calling agent via Folks Finance xALGO pool.
        The preceding transaction in the group must be a Payment of ALGO
        to this contract address.
        Must be preceded (group_index - 1) by a Payment tx.
        """
        agent = Txn.sender
        assert self.agents.maybe(agent)[1], "agent not registered"
        record = self.agents.maybe(agent)[0].copy()

        # Determine staked amount from the payment in the group
        payment_amount = op.GTxn.amount(Txn.group_index - 1)
        assert payment_amount >= UInt64(1_000_000), "minimum stake is 1 ALGO"

        xalgo_app = UInt64(XALGO_APP_ID_TESTNET)

        if xalgo_app > UInt64(0):
            # Deposit into Folks Finance xALGO pool via inner transaction
            result = itxn.ApplicationCall(
                app_id=Application(xalgo_app),
                app_args=(b"depositAlgo",),
                fee=UInt64(2000),
            ).submit()
            # xALGO received = payment_amount (1:1 approximate at launch)
            # In practice, the exchange rate is > 1 ALGO per xALGO
            record.xalgo_balance = arc4.UInt64(record.xalgo_balance.native + payment_amount)
        else:
            # Fallback when xALGO app not configured (testnet placeholder)
            record.xalgo_balance = arc4.UInt64(record.xalgo_balance.native + payment_amount)

        record.stake_algo = arc4.UInt64(record.stake_algo.native + payment_amount)
        record.score_cached_at_block = arc4.UInt64(0)  # invalidate cache
        self.agents[agent] = record.copy()

    @arc4.abimethod
    def slash_stake(
        self,
        agent: arc4.Address,
        slash_amount: arc4.UInt64,
    ) -> None:
        """
        Slash a portion of an agent's stake on upheld dispute.
        Only callable by admin.
        """
        assert Txn.sender == self.admin.value, "admin only"

        agent_account = Account(agent.bytes)
        assert self.agents.maybe(agent_account)[1], "agent not registered"
        record = self.agents.maybe(agent_account)[0].copy()
        actual_slash = slash_amount.native
        if actual_slash > record.stake_algo.native:
            actual_slash = record.stake_algo.native

        record.stake_algo = arc4.UInt64(record.stake_algo.native - actual_slash)
        if record.xalgo_balance.native >= actual_slash:
            record.xalgo_balance = arc4.UInt64(record.xalgo_balance.native - actual_slash)
        else:
            record.xalgo_balance = arc4.UInt64(0)

        record.score_cached_at_block = arc4.UInt64(0)
        self.agents[agent_account] = record.copy()

    @arc4.abimethod
    def unstake_from_agent(self, amount: arc4.UInt64) -> None:
        """Withdraw stake (minus any holds for pending disputes)."""
        agent = Txn.sender
        assert self.agents.maybe(agent)[1], "agent not registered"
        record = self.agents.maybe(agent)[0].copy()
        available = UInt64(0)
        if record.stake_algo.native > record.pending_dispute_stake.native:
            available = record.stake_algo.native - record.pending_dispute_stake.native

        assert amount.native <= available, "insufficient withdrawable stake"

        record.stake_algo = arc4.UInt64(record.stake_algo.native - amount.native)
        if record.xalgo_balance.native >= amount.native:
            record.xalgo_balance = arc4.UInt64(record.xalgo_balance.native - amount.native)
        else:
            record.xalgo_balance = arc4.UInt64(0)

        # Return ALGO to agent via inner payment
        itxn.Payment(
            receiver=agent,
            amount=amount.native,
            fee=UInt64(1000),
        ).submit()

        record.score_cached_at_block = arc4.UInt64(0)
        self.agents[agent] = record.copy()

    # =========================================================================
    # Dispute Filing (Rules A + B; Rule C deferred to Milestone 1)
    # =========================================================================

    @arc4.abimethod
    def file_dispute(
        self,
        disputed_agent: arc4.Address,
        tx_amount: arc4.UInt64,
    ) -> UInt64:
        """
        File a dispute against a recent settlement.
        Rule A: disputer must provide stake = 2× tx_amount (via preceding Payment tx).
        Rule B: dispute impact = (tx_amount / total_volume) × base_penalty — negligible
                against high-volume legitimate agents.
        Returns the dispute ID.
        """
        disputer = Txn.sender
        disputed = Account(disputed_agent.bytes)

        assert self.agents.maybe(disputed)[1], "disputed agent not registered"
        record = self.agents.maybe(disputed)[0].copy()

        # Verify Rule A stake (preceding Payment tx in the group)
        stake_payment = op.GTxn.amount(Txn.group_index - 1)
        required_stake = tx_amount.native * UInt64(DISPUTE_STAKE_MULTIPLIER)
        assert stake_payment >= required_stake, "insufficient dispute stake"

        dispute_id = self.dispute_counter.value
        self.dispute_counter.value = dispute_id + UInt64(1)

        dispute_key = op.itob(dispute_id)

        dispute = DisputeRecord(
            disputer=arc4.Address(disputer.bytes),
            disputed_agent=arc4.Address(disputed.bytes),
            tx_amount=tx_amount,
            stake_locked=arc4.UInt64(stake_payment),
            filed_at_block=arc4.UInt64(Global.round),
            resolved=arc4.Bool(False),
            upheld=arc4.Bool(False),
        )
        self.disputes[dispute_key] = dispute.copy()

        # Lock stake in pending pool (recorded on the disputed agent's record)
        record.pending_dispute_stake = arc4.UInt64(
            record.pending_dispute_stake.native + stake_payment
        )
        record.dispute_count = arc4.UInt64(record.dispute_count.native + 1)
        record.dispute_volume = arc4.UInt64(record.dispute_volume.native + tx_amount.native)
        record.score_cached_at_block = arc4.UInt64(0)

        self.agents[disputed] = record.copy()
        return dispute_id

    @arc4.abimethod
    def resolve_dispute(
        self,
        dispute_id: arc4.UInt64,
        upheld: arc4.Bool,
    ) -> None:
        """
        Resolve a dispute (admin only in MVP; Rule C automation in Milestone 1).
        If upheld=True: slash agent stake, disputer keeps locked stake.
        If upheld=False: disputer loses 50% of locked stake to agent as compensation.
        """
        assert Txn.sender == self.admin.value, "admin only"

        dispute_key = op.itob(dispute_id.native)
        assert self.disputes.maybe(dispute_key)[1], "dispute not found"
        dispute = self.disputes.maybe(dispute_key)[0].copy()
        assert not dispute.resolved.native, "already resolved"

        dispute.resolved = arc4.Bool(True)
        dispute.upheld = upheld

        disputed = Account(dispute.disputed_agent.bytes)
        assert self.agents.maybe(disputed)[1], "disputed agent not found"
        record = self.agents.maybe(disputed)[0].copy()

        # Release pending stake lock
        if record.pending_dispute_stake.native >= dispute.stake_locked.native:
            record.pending_dispute_stake = arc4.UInt64(
                record.pending_dispute_stake.native - dispute.stake_locked.native
            )

        if upheld.native:
            # Penalty: deduct proportional impact from agent's dispute ratio
            # (already captured in dispute_count and dispute_volume)
            # Slash agent's stake proportionally
            slash = dispute.tx_amount.native
            if slash > record.stake_algo.native:
                slash = record.stake_algo.native
            record.stake_algo = arc4.UInt64(record.stake_algo.native - slash)
            if record.xalgo_balance.native >= slash:
                record.xalgo_balance = arc4.UInt64(record.xalgo_balance.native - slash)
            else:
                record.xalgo_balance = arc4.UInt64(0)
        else:
            # Invalid dispute: slash 50% of locked stake, send to disputed agent
            slash_amount = (dispute.stake_locked.native * UInt64(DISPUTE_SLASH_PERCENT)) // UInt64(100)
            # Remove penalty from dispute_count since dispute was invalid
            if record.dispute_count.native > UInt64(0):
                record.dispute_count = arc4.UInt64(record.dispute_count.native - 1)
            if record.dispute_volume.native >= dispute.tx_amount.native:
                record.dispute_volume = arc4.UInt64(
                    record.dispute_volume.native - dispute.tx_amount.native
                )
            # Send slashed funds to the disputed agent as compensation
            itxn.Payment(
                receiver=disputed,
                amount=slash_amount,
                fee=UInt64(1000),
            ).submit()

        record.score_cached_at_block = arc4.UInt64(0)
        self.agents[disputed] = record.copy()
        self.disputes[dispute_key] = dispute.copy()

    # =========================================================================
    # Endorsement (Signal 4)
    # =========================================================================

    @arc4.abimethod
    def endorse_agent(
        self,
        endorsee: arc4.Address,
        stake_amount: arc4.UInt64,
    ) -> None:
        """
        Endorse another agent by staking ALGO behind them.
        Endorser must be Verified tier (score ≥ 80).
        Preceding tx must be a Payment of stake_amount to this contract.
        """
        endorser = Txn.sender
        endorsee_account = Account(endorsee.bytes)

        assert endorser != endorsee_account, "cannot self-endorse"

        assert self.agents.maybe(endorser)[1], "endorser not registered"
        assert self.agents.maybe(endorsee_account)[1], "endorsee not registered"
        er_record = self.agents.maybe(endorser)[0].copy()
        ee_record = self.agents.maybe(endorsee_account)[0].copy()

        # Check endorser is Verified tier
        endorser_score = er_record.cached_score.native
        assert endorser_score >= UInt64(ENDORSEMENT_MIN_SCORE), "endorser must be Verified tier"

        # Verify stake payment
        payment = op.GTxn.amount(Txn.group_index - 1)
        assert payment >= stake_amount.native, "stake payment mismatch"

        # Endorsement key = endorser_bytes + endorsee_bytes
        endorsement_key = endorser.bytes + endorsee_account.bytes

        endorsement = EndorsementRecord(
            endorser=arc4.Address(endorser.bytes),
            endorsee=arc4.Address(endorsee_account.bytes),
            stake_amount=arc4.UInt64(payment),
            endorser_score_at_time=arc4.UInt64(endorser_score),
            endorsed_at_block=arc4.UInt64(Global.round),
            active=arc4.Bool(True),
        )
        self.endorsements[endorsement_key] = endorsement.copy()

        # Update endorsee's aggregate endorsement score
        # endorsement_score += (stake * endorser_score / 100) / 1_000_000 (normalized)
        contribution = (payment * endorser_score) // UInt64(100)
        ee_record.endorsement_score = arc4.UInt64(
            ee_record.endorsement_score.native + contribution
        )
        ee_record.score_cached_at_block = arc4.UInt64(0)
        self.agents[endorsee_account] = ee_record.copy()

    # =========================================================================
    # Reputation Sandbox Certification
    # =========================================================================

    @arc4.abimethod
    def set_sandbox_certified(
        self,
        agent: arc4.Address,
        scenarios_passed: arc4.UInt64,
    ) -> None:
        """
        Issue or update Reputation Sandbox certificate for an agent.
        Only callable by the sandbox_authority.
        """
        assert Txn.sender == self.sandbox_authority.value, "sandbox authority only"

        agent_account = Account(agent.bytes)
        assert self.agents.maybe(agent_account)[1], "agent not registered"
        record = self.agents.maybe(agent_account)[0].copy()
        record.sandbox_scenarios_passed = scenarios_passed
        record.sandbox_certified = arc4.Bool(
            scenarios_passed.native >= UInt64(SANDBOX_FULL_CERT_SCENARIOS)
        )
        record.score_cached_at_block = arc4.UInt64(0)
        self.agents[agent_account] = record.copy()

    # =========================================================================
    # EURO Attestation (Quantos bonus track)
    # =========================================================================

    @arc4.abimethod
    def set_euro_attestation(self, agent: arc4.Address) -> None:
        """
        Set the EURO identity attestation flag for an agent.
        Only callable by the Quantos oracle address (euro_oracle).
        """
        assert Txn.sender == self.euro_oracle.value, "euro oracle only"

        agent_account = Account(agent.bytes)
        assert self.agents.maybe(agent_account)[1], "agent not registered"
        record = self.agents.maybe(agent_account)[0].copy()
        record.euro_attested = arc4.Bool(True)
        record.score_cached_at_block = arc4.UInt64(0)
        self.agents[agent_account] = record.copy()

    # =========================================================================
    # Genesis Protocol (Phase 0 cold-start bootstrapping)
    # =========================================================================

    @arc4.abimethod
    def genesis_initialize(
        self,
        member1: arc4.Address,
        member2: arc4.Address,
        member3: arc4.Address,
    ) -> None:
        """
        Assign Genesis Score 50 to the founding cohort (max 3 in MVP).
        Scores are transparently declared, time-limited, and decay automatically.
        Only callable by admin.
        """
        assert Txn.sender == self.admin.value, "admin only"
        expiry = Global.round + UInt64(GENESIS_DECAY_BLOCKS)

        for member_addr in (member1, member2, member3):
            member = Account(member_addr.bytes)
            if self.agents.maybe(member)[1]:
                record = self.agents.maybe(member)[0].copy()
                record.genesis_score = arc4.UInt64(GENESIS_SCORE)
                record.genesis_expiry_block = arc4.UInt64(expiry)
                record.score_cached_at_block = arc4.UInt64(0)
                self.agents[member] = record.copy()

    @arc4.abimethod
    def update_admin(self, new_admin: arc4.Address) -> None:
        """Transfer admin role. Only current admin."""
        assert Txn.sender == self.admin.value, "admin only"
        self.admin.value = Account(new_admin.bytes)

    @arc4.abimethod
    def update_euro_oracle(self, new_oracle: arc4.Address) -> None:
        """Update the Quantos euro oracle address."""
        assert Txn.sender == self.admin.value, "admin only"
        self.euro_oracle.value = Account(new_oracle.bytes)

    # =========================================================================
    # Internal — Score Computation
    # =========================================================================

    @subroutine
    def _compute_score(
        self,
        record: AgentRecord,
        current_block: UInt64,
    ) -> tuple[UInt64, UInt64, UInt64, UInt64, UInt64, UInt64]:
        """
        Compute the 5-signal score. All arithmetic is integer-based.
        Returns (final_score, s1, s2, s3, s4, s5) each in range 0–100.
        """
        # --- Signal 1: Settlement Finality Rate (25%) ---
        s1 = UInt64(0)
        denom1 = record.settlement_count.native + UInt64(1)
        s1 = (record.confirmed_settlements.native * UInt64(100)) // denom1

        # --- Signal 2: Counterparty Diversity (20%) ---
        # Soft-cap at MAX_DIVERSITY_COUNTERPARTIES with square-root scaling
        # score = min(100, sqrt(unique) * 10)  → 100 unique → score 100
        unique = record.unique_counterparty_count.native
        if unique > UInt64(MAX_DIVERSITY_COUNTERPARTIES):
            unique = UInt64(MAX_DIVERSITY_COUNTERPARTIES)
        # Integer sqrt approximation: isqrt(x) via Newton's method
        s2 = self._isqrt(unique) * UInt64(10)
        if s2 > UInt64(100):
            s2 = UInt64(100)

        # --- Signal 3: Time-Weighted Activity (20%) ---
        # Penalise long inactivity. Full score if active in last 1440 blocks.
        # Score decays linearly to 0 at DECAY_HALF_LIFE_DAYS * BLOCKS_PER_SCORING_DAY.
        blocks_since_activity = current_block - record.last_update_block.native
        max_idle = UInt64(DECAY_HALF_LIFE_DAYS * BLOCKS_PER_SCORING_DAY)
        if blocks_since_activity >= max_idle:
            s3 = UInt64(0)
        else:
            s3 = ((max_idle - blocks_since_activity) * UInt64(100)) // max_idle

        # Additionally factor in time-weighted volume for agents with real history
        if record.time_weighted_volume.native > UInt64(0) and record.total_volume.native > UInt64(0):
            tw_ratio = (record.time_weighted_volume.native * UInt64(100)) // (
                record.total_volume.native * UInt64(1000) + UInt64(1)
            )
            if tw_ratio > UInt64(100):
                tw_ratio = UInt64(100)
            # Blend: 70% recency score + 30% volume consistency
            s3 = (s3 * UInt64(70) + tw_ratio * UInt64(30)) // UInt64(100)

        # --- Signal 4: Stake-Weighted Endorsement (20%) ---
        # endorsement_score stored as sum(stake * endorser_score / 100)
        # Normalize to 0–100: cap at 100_000_000 (= 1000 ALGO × score 100)
        max_endorsement = UInt64(100_000_000_000)  # 100,000 ALGO at max score
        es = record.endorsement_score.native
        if es >= max_endorsement:
            s4 = UInt64(100)
        else:
            s4 = (es * UInt64(100)) // max_endorsement

        # --- Signal 5: Dispute Ratio (10%) ---
        # Score decreases proportionally with dispute rate
        s5 = UInt64(100)
        if record.dispute_count.native > UInt64(0) and record.settlement_count.native > UInt64(0):
            # Rule B: dispute weight = dispute_amount / total_volume (capped at 1)
            dispute_ratio = (record.dispute_volume.native * UInt64(100)) // (
                record.total_volume.native + UInt64(1)
            )
            if dispute_ratio > UInt64(100):
                dispute_ratio = UInt64(100)
            s5 = UInt64(100) - dispute_ratio

        # Genesis score contribution (decays over GENESIS_DECAY_BLOCKS)
        genesis_bonus = UInt64(0)
        if record.genesis_score.native > UInt64(0) and record.genesis_expiry_block.native > current_block:
            blocks_left = record.genesis_expiry_block.native - current_block
            genesis_bonus = (record.genesis_score.native * blocks_left) // UInt64(GENESIS_DECAY_BLOCKS)
            if genesis_bonus > record.genesis_score.native:
                genesis_bonus = record.genesis_score.native

        # --- Weighted sum ---
        weighted = (
            s1 * UInt64(WEIGHT_FINALITY)
            + s2 * UInt64(WEIGHT_DIVERSITY)
            + s3 * UInt64(WEIGHT_DECAY)
            + s4 * UInt64(WEIGHT_ENDORSEMENT)
            + s5 * UInt64(WEIGHT_DISPUTE)
        ) // UInt64(100)

        # Add genesis bonus (additive, up to its declared value)
        final_score = weighted + genesis_bonus

        # Penalty: −15 per upheld dispute flag
        if record.dispute_count.native > UInt64(0):
            dispute_ratio_check = (record.dispute_count.native * UInt64(100)) // (
                record.settlement_count.native + UInt64(1)
            )
            if dispute_ratio_check > UInt64(10):  # > 10% dispute rate
                penalty = UInt64(DISPUTE_PENALTY_POINTS)
                if final_score > penalty:
                    final_score = final_score - penalty
                else:
                    final_score = UInt64(0)

        # Sandbox certification bonus: +5 points
        if record.sandbox_certified.native:
            final_score = final_score + UInt64(5)

        # Hard cap
        if final_score > UInt64(MAX_SCORE):
            final_score = UInt64(MAX_SCORE)

        return final_score, s1, s2, s3, s4, s5

    @subroutine
    def _build_score_result(
        self,
        record: AgentRecord,
        is_cached: bool,
    ) -> ScoreResult:
        """Construct a ScoreResult from a record."""
        score = record.cached_score.native
        tier = self._score_to_tier(score)

        # Recompute signals for display (cheap since cache is already set)
        _final, s1, s2, s3, s4, s5 = self._compute_score(record, Global.round)

        return ScoreResult(
            score=arc4.UInt64(score),
            tier=arc4.UInt8(tier),
            signal_finality=arc4.UInt64(s1),
            signal_diversity=arc4.UInt64(s2),
            signal_decay=arc4.UInt64(s3),
            signal_endorsement=arc4.UInt64(s4),
            signal_dispute=arc4.UInt64(s5),
            settlement_count=record.settlement_count,
            dispute_count=record.dispute_count,
            total_volume=record.total_volume,
            stake_algo=record.stake_algo,
            xalgo_balance=record.xalgo_balance,
            sandbox_certified=record.sandbox_certified,
            sandbox_scenarios=record.sandbox_scenarios_passed,
            euro_attested=record.euro_attested,
            genesis_score=record.genesis_score,
            genesis_expiry_block=record.genesis_expiry_block,
            caution_flag=record.caution_flag,
            is_cached=arc4.Bool(is_cached),
            last_update_block=record.last_update_block,
        )

    @subroutine
    def _score_to_tier(self, score: UInt64) -> UInt64:
        """Map score to tier index: 0=Scout 1=Reliable 2=Trusted 3=Verified 4=Elite."""
        if score >= UInt64(TIER_ELITE):
            return UInt64(4)
        if score >= UInt64(TIER_VERIFIED):
            return UInt64(3)
        if score >= UInt64(TIER_TRUSTED):
            return UInt64(2)
        if score >= UInt64(TIER_RELIABLE):
            return UInt64(1)
        return UInt64(0)

    @subroutine
    def _apply_decay(self, volume: UInt64, blocks_elapsed: UInt64) -> UInt64:
        """
        Apply exponential decay to time-weighted volume.
        Approximation: 1% decay per BLOCKS_PER_SCORING_DAY blocks.
        Uses integer arithmetic: v_new = v_old * (100 - elapsed_days) / 100
        Capped at 99% decay to keep recent history meaningful.
        """
        if volume == UInt64(0):
            return UInt64(0)
        days = blocks_elapsed // UInt64(BLOCKS_PER_SCORING_DAY)
        if days == UInt64(0):
            return volume
        if days >= UInt64(99):
            # Near-zero after 99 scoring-days
            return volume // UInt64(100)
        retention = UInt64(100) - days
        return (volume * retention) // UInt64(100)

    @subroutine
    def _isqrt(self, n: UInt64) -> UInt64:
        """Integer square root via Newton's method (AVM-safe)."""
        if n == UInt64(0):
            return UInt64(0)
        if n < UInt64(4):
            return UInt64(1)
        # Initial estimate
        x = n // UInt64(2)
        # 8 iterations is sufficient for values up to ~1e18
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        x = (x + n // x) // UInt64(2)
        return x

    @subroutine
    def _counterparty_key(self, agent: Account, counterparty: Account) -> Bytes:
        """Build composite box key for unique-counterparty tracking."""
        return agent.bytes + counterparty.bytes
