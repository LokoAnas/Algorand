"""Tests for Signal 5 — Dispute Ratio (10% weight). Rules A + B."""


BASE_PENALTY = 15  # score points


def dispute_ratio_score(dispute_volume: int, total_volume: int) -> int:
    """Signal 5: 100 - dispute_volume * 100 // (total_volume + 1)."""
    return 100 - dispute_volume * 100 // (total_volume + 1)


def rule_a_stake(tx_amount: int) -> int:
    """Rule A: disputer must lock 2× tx value."""
    return tx_amount * 2


def rule_b_impact(dispute_value: int, total_volume: int, base_penalty: int = BASE_PENALTY) -> float:
    """Rule B: dispute impact = (dispute_value / total_volume) × base_penalty."""
    if total_volume == 0:
        return 0.0
    return (dispute_value / total_volume) * base_penalty


class TestDisputeRatio:
    def test_no_disputes(self):
        """Zero disputes → score = 100."""
        assert dispute_ratio_score(0, 1_000_000) == 100

    def test_all_disputed(self):
        """All volume disputed → score near 0."""
        score = dispute_ratio_score(1_000_000, 1_000_000)
        assert score <= 1

    def test_10pct_disputes(self):
        """10% dispute rate → score ~90."""
        score = dispute_ratio_score(100_000, 1_000_000)
        assert 85 <= score <= 95

    def test_zero_volume_edge(self):
        """No volume, no disputes → no division by zero."""
        score = dispute_ratio_score(0, 0)
        assert score == 100

    def test_rule_a_2x_stake(self):
        """Rule A: stake required = 2× dispute tx value."""
        tx = 10
        assert rule_a_stake(tx) == 20

    def test_rule_a_micro_dispute(self):
        """Rule A: disputing $0.00001 requires $0.00002 in stake."""
        tx = 10  # microUSDC equivalent
        stake = rule_a_stake(tx)
        assert stake == 20

    def test_rule_b_negligible_vs_high_volume(self):
        """Rule B: micro-dispute against high-volume agent → negligible impact."""
        impact = rule_b_impact(10, 500_000_000, BASE_PENALTY)
        assert impact < 0.001  # less than 0.001%

    def test_rule_b_significant_vs_low_volume(self):
        """Rule B: same dispute against low-volume agent → more significant."""
        low_vol  = rule_b_impact(10, 100, BASE_PENALTY)
        high_vol = rule_b_impact(10, 500_000_000, BASE_PENALTY)
        assert low_vol > high_vol

    def test_penalty_flag_threshold(self):
        """Dispute ratio > 10% triggers -15 penalty flag."""
        # >10% disputes on 100 total volume: 11 * 100 // 101 = 10 → 100 - 10 = 90
        # With 20 disputes on 100: 20 * 100 // 101 = 19 → 100 - 19 = 81 < 90
        score = dispute_ratio_score(20, 100)
        assert score < 90  # would trigger penalty

    def test_weight_contribution(self):
        """Signal 5 10% weight applied."""
        raw = dispute_ratio_score(0, 1_000_000)
        contribution = raw * 10 // 100
        assert contribution == 10
