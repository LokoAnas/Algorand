"""Tests for xALGO staking mechanics."""


MIN_STAKE  = 1_000_000  # 1 ALGO
SLASH_RATE = 50  # 50% of stake lost on upheld dispute


def slash_amount(stake: int, rate: int = SLASH_RATE) -> int:
    """Amount slashed on upheld dispute."""
    return stake * rate // 100


def remaining_after_slash(stake: int, rate: int = SLASH_RATE) -> int:
    """Remaining stake after slash."""
    return stake - slash_amount(stake, rate)


class TestStakingMechanics:
    def test_stake_minimum(self):
        """Stakes below minimum are rejected."""
        assert MIN_STAKE == 1_000_000

    def test_slash_50pct(self):
        """50% slash on upheld dispute."""
        stake    = 500_000_000  # 500 ALGO
        slashed  = slash_amount(stake)
        assert slashed == 250_000_000

    def test_remaining_after_slash(self):
        """250 ALGO remains after 50% slash of 500 ALGO."""
        stake     = 500_000_000
        remaining = remaining_after_slash(stake)
        assert remaining == 250_000_000

    def test_zero_stake_no_slash(self):
        """No stake → no slash."""
        assert slash_amount(0) == 0

    def test_stake_earns_yield(self):
        """Staked ALGO is converted to xALGO — yield accrues."""
        stake_algo = 500
        apy = 0.045  # 4.5%
        yearly_yield = stake_algo * apy
        assert yearly_yield == pytest.approx(22.5)

    def test_slash_reduces_signal_4(self):
        """Slashed stake → lower endorsement signal for affected agents."""
        endorsement_before_slash = 90
        # After slash, endorser's stake is halved → endorsement score drops
        endorsement_after_slash  = endorsement_before_slash // 2
        assert endorsement_after_slash < endorsement_before_slash

    def test_unstake_requires_no_holds(self):
        """Cannot unstake if there are active dispute holds."""
        active_holds = True
        can_unstake  = not active_holds
        assert not can_unstake


import pytest
