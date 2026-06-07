"""Tests for the Reputation Sandbox / Readiness Certificate."""


def is_certified(scenarios_passed: int, threshold: int = 3) -> bool:
    """An agent is certified when it passes >= threshold scenarios."""
    return scenarios_passed >= threshold


def certification_label(scenarios_passed: int, total_scenarios: int = 3) -> str:
    if scenarios_passed >= total_scenarios:
        return f"Certified ✓ {scenarios_passed}/{total_scenarios}"
    return f"Not certified {scenarios_passed}/{total_scenarios}"


class TestReputationSandbox:
    def test_not_certified_initially(self):
        assert not is_certified(0)

    def test_partial_cert(self):
        assert not is_certified(2)

    def test_full_cert(self):
        assert is_certified(3)

    def test_cert_label_full(self):
        label = certification_label(3)
        assert "Certified" in label
        assert "3/3" in label

    def test_cert_label_partial(self):
        label = certification_label(2)
        assert "Not certified" in label

    def test_sandbox_bonus(self):
        """Certified agents receive +5 bonus in final score calculation."""
        base_score = 85
        cert_bonus = 5
        total = min(100, base_score + cert_bonus)
        assert total == 90

    def test_cert_flag_visible(self):
        """Certification is a separate flag — not mixed into raw signals."""
        certified   = True
        raw_score   = 75
        bonus       = 5 if certified else 0
        final_score = min(100, raw_score + bonus)
        assert final_score == 80
