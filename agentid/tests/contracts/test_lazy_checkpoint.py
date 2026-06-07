"""Tests for the lazy checkpointing cache logic."""

STALENESS_WINDOW = 100  # blocks


def is_cache_fresh(current_block: int, last_computed_block: int) -> bool:
    """Return True if cached score is within the staleness window."""
    return (current_block - last_computed_block) < STALENESS_WINDOW


class TestLazyCheckpoint:
    def test_fresh_cache(self):
        """Cache computed 50 blocks ago is still fresh."""
        assert is_cache_fresh(1050, 1000)

    def test_stale_cache(self):
        """Cache computed 100 blocks ago is stale."""
        assert not is_cache_fresh(1100, 1000)

    def test_exactly_at_window_edge(self):
        """At exactly 99 blocks: still fresh."""
        assert is_cache_fresh(1099, 1000)

    def test_just_over_window(self):
        """At 100 blocks: stale, must recompute."""
        assert not is_cache_fresh(1100, 1000)

    def test_freshly_computed(self):
        """Just computed this block → always fresh."""
        assert is_cache_fresh(1000, 1000)

    def test_large_block_gap(self):
        """1000-block gap → definitely stale."""
        assert not is_cache_fresh(2000, 1000)

    def test_cache_reduces_redundant_compute(self):
        """50 reads in same window → 0 recomputes needed."""
        last_computed = 1000
        reads = [is_cache_fresh(1000 + i, last_computed) for i in range(50)]
        assert all(reads)  # all cache hits

    def test_single_recompute_per_window(self):
        """After staleness, one recompute then fresh for another 100 blocks."""
        last_computed = 1000
        # At block 1100 — stale
        assert not is_cache_fresh(1100, last_computed)
        # After recompute at 1100
        new_computed = 1100
        # Block 1150 — fresh again
        assert is_cache_fresh(1150, new_computed)
