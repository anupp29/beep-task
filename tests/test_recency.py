import pytest
from jobfeed.recency import recency_score


class TestRecencyScoreBasicCases:
    """Test happy path and basic functionality."""

    def test_recency_score_none_days_ago_returns_zero(self):
        """days_ago=None should return 0.0 regardless of half_life."""
        assert recency_score(None) == 0.0
        assert recency_score(None, half_life=7) == 0.0
        assert recency_score(None, half_life=30) == 0.0

    def test_recency_score_zero_or_negative_days_ago_returns_one(self):
        """days_ago <= 0 (today or future) should return 1.0."""
        assert recency_score(0) == 1.0
        assert recency_score(-1) == 1.0
        assert recency_score(-10) == 1.0

    def test_recency_score_at_half_life_returns_half(self):
        """At half_life days, score should be 0.5."""
        assert recency_score(14, half_life=14) == 0.5
        assert recency_score(7, half_life=7) == 0.5
        assert recency_score(30, half_life=30) == 0.5

    def test_recency_score_typical_decay(self):
        """Test typical exponential decay at various time points."""
        # After 7 days with half-life 14, score = 0.5^(7/14) = 0.5^0.5 ≈ 0.7071
        score_7 = recency_score(7, half_life=14)
        assert 0.70 < score_7 < 0.71

        # After 28 days (2 half-lives), score = 0.5^2 = 0.25
        assert recency_score(28, half_life=14) == 0.25

        # After 42 days (3 half-lives), score = 0.5^3 = 0.125
        assert recency_score(42, half_life=14) == 0.125


class TestRecencyScoreInvalidHalfLife:
    """Test behavior with invalid half_life values."""

    def test_half_life_zero_returns_zero(self):
        """half_life=0 should return 0.0 regardless of days_ago."""
        assert recency_score(5, half_life=0) == 0.0
        assert recency_score(0, half_life=0) == 0.0
        assert recency_score(100, half_life=0) == 0.0

    def test_half_life_negative_returns_zero(self):
        """Negative half_life should return 0.0."""
        assert recency_score(5, half_life=-1) == 0.0
        assert recency_score(5, half_life=-14) == 0.0
        assert recency_score(0, half_life=-1) == 0.0


class TestRecencyScoreBoundaryValues:
    """Test boundary and edge case inputs."""

    def test_recency_score_very_old_approaches_zero(self):
        """Very old items should have very low scores."""
        # After 100 days with half-life 14: 0.5^(100/14) ≈ 0.0012
        score = recency_score(100, half_life=14)
        assert score < 0.01
        assert score > 0.0

    def test_recency_score_one_day_with_different_half_lives(self):
        """One day with different half-lives."""
        # 1 day with half-life 14: 0.5^(1/14) ≈ 0.9517
        score_14 = recency_score(1, half_life=14)
        assert score_14 == 0.9517

        # 1 day with half-life 7: 0.5^(1/7) ≈ 0.9057
        score_7 = recency_score(1, half_life=7)
        assert score_7 == 0.9057

    def test_recency_score_rounding_to_four_decimals(self):
        """Score should be rounded to exactly 4 decimals."""
        # 1 day with half-life 14: 0.5^(1/14) ≈ 0.95242...
        score = recency_score(1, half_life=14)
        # Check that it has at most 4 decimals when represented
        assert len(str(score).split('.')[-1]) <= 4

    def test_recency_score_large_days_ago(self):
        """Very large days_ago should approach 0.0."""
        score = recency_score(1000, half_life=14)
        assert score == 0.0  # Rounded to 0.0


class TestRecencyScoreParameterized:
    """Parametrized tests for comprehensive coverage."""

    @pytest.mark.parametrize("days_ago,half_life,expected", [
        (0, 14, 1.0),
        (1, 14, 0.9517),
        (7, 14, 0.7071),
        (14, 14, 0.5),
        (28, 14, 0.25),
        (2, 7, round(0.5 ** (2 / 7), 4)),
        (3, 10, round(0.5 ** (3 / 10), 4)),
        (5, 20, round(0.5 ** (5 / 20), 4)),
    ])
    def test_recency_score_values(self, days_ago, half_life, expected):
        """Test recency score calculation against expected values."""
        assert recency_score(days_ago, half_life=half_life) == expected

    @pytest.mark.parametrize("half_life", [0, -1, -5, -100])
    def test_recency_score_invalid_half_life(self, half_life):
        """Test that any non-positive half_life returns 0.0."""
        assert recency_score(5, half_life=half_life) == 0.0
        assert recency_score(0, half_life=half_life) == 0.0

    @pytest.mark.parametrize("days_ago", [0, -1, -5, -100])
    def test_recency_score_non_positive_days_ago(self, days_ago):
        """Test that days_ago <= 0 returns 1.0."""
        assert recency_score(days_ago, half_life=14) == 1.0
        assert recency_score(days_ago, half_life=30) == 1.0
