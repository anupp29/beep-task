"""Tests for location matching utility."""

import pytest
from jobfeed.location_match import location_score


class TestLocationScoreMatching:
    """Test cases for exact location matching."""

    def test_exact_match_returns_1_0(self):
        """Score 1.0 when job_city exactly matches a preferred city."""
        assert location_score("Bangalore", ["Bangalore"]) == 1.0

    def test_case_insensitive_matching(self):
        """Score 1.0 regardless of case."""
        assert location_score("bangalore", ["Bangalore"]) == 1.0
        assert location_score("BANGALORE", ["bangalore"]) == 1.0
        assert location_score("BanGalore", ["BANGALORE"]) == 1.0

    def test_whitespace_stripped_matching(self):
        """Score 1.0 when whitespace is stripped."""
        assert location_score("  Bangalore  ", ["Bangalore"]) == 1.0
        assert location_score("Bangalore", ["  Bangalore  "]) == 1.0
        assert location_score("  Bangalore  ", ["  Bangalore  "]) == 1.0

    def test_match_in_multiple_cities(self):
        """Score 1.0 when job_city matches any city in preferred list."""
        assert location_score("Pune", ["Bangalore", "Pune", "Delhi"]) == 1.0
        assert location_score("Delhi", ["Bangalore", "Pune", "Delhi"]) == 1.0
        assert location_score("Bangalore", ["Bangalore", "Pune", "Delhi"]) == 1.0

    def test_case_and_whitespace_combined(self):
        """Score 1.0 with both case and whitespace variations."""
        assert location_score("  BANGALORE  ", ["bangalore"]) == 1.0
        assert location_score("bengaluru", ["  BENGALURU  "]) == 1.0


class TestLocationScoreRemote:
    """Test cases for remote job scoring."""

    def test_remote_no_match_returns_0_8(self):
        """Score 0.8 when job is remote but city doesn't match."""
        assert location_score("Mumbai", ["Bangalore"], is_remote=True) == 0.8

    def test_remote_with_none_city_returns_0_8(self):
        """Score 0.8 when job is remote and city is None."""
        assert location_score(None, ["Bangalore"], is_remote=True) == 0.8

    def test_remote_with_empty_preferred_list_returns_0_8(self):
        """Score 0.8 when remote even with empty preferred list."""
        assert location_score("Bangalore", [], is_remote=True) == 0.8

    def test_remote_preference_over_location_match_mismatch(self):
        """When city matches, prefer location match (1.0) over remote (0.8)."""
        assert location_score("Bangalore", ["Bangalore"], is_remote=True) == 1.0


class TestLocationScoreNoMatch:
    """Test cases for no match scenarios."""

    def test_no_match_returns_0_0(self):
        """Score 0.0 when city doesn't match and job is not remote."""
        assert location_score("Mumbai", ["Bangalore"], is_remote=False) == 0.0

    def test_no_match_default_is_remote_false_returns_0_0(self):
        """Score 0.0 when is_remote defaults to False."""
        assert location_score("Mumbai", ["Bangalore"]) == 0.0

    def test_none_city_no_remote_returns_0_0(self):
        """Score 0.0 when city is None and not remote."""
        assert location_score(None, ["Bangalore"], is_remote=False) == 0.0
        assert location_score(None, ["Bangalore"]) == 0.0

    def test_empty_preferred_cities_no_remote_returns_0_0(self):
        """Score 0.0 when preferred cities list is empty and not remote."""
        assert location_score("Bangalore", [], is_remote=False) == 0.0
        assert location_score("Bangalore", []) == 0.0


class TestLocationScoreBoundary:
    """Test boundary and edge cases."""

    def test_empty_job_city_string_no_match(self):
        """Empty string job_city doesn't match."""
        assert location_score("", ["Bangalore"]) == 0.0

    def test_whitespace_only_job_city_no_match(self):
        """Whitespace-only job_city normalizes to empty string."""
        assert location_score("   ", ["Bangalore"]) == 0.0

    def test_empty_string_in_preferred_cities(self):
        """Empty strings in preferred cities can match whitespace-only job_city."""
        assert location_score("   ", [""]) == 1.0

    def test_duplicate_preferred_cities(self):
        """Duplicate cities in preferred list don't affect matching."""
        assert location_score("Bangalore", ["Bangalore", "Bangalore"]) == 1.0

    def test_many_preferred_cities(self):
        """Matching works with large preferred cities list."""
        cities = [f"City{i}" for i in range(100)]
        cities.append("Bangalore")
        assert location_score("Bangalore", cities) == 1.0

    def test_special_characters_in_city_names(self):
        """City names with special characters are matched correctly."""
        assert location_score("New York", ["New York"]) == 1.0
        assert location_score("São Paulo", ["São Paulo"]) == 1.0
        assert location_score("san jose", ["San José"]) != 1.0  # Different character

    def test_none_vs_empty_string(self):
        """None city is different from empty string."""
        assert location_score(None, [""], is_remote=False) == 0.0
        assert location_score("", [""], is_remote=False) == 1.0


class TestLocationScoreParametrized:
    """Parametrized tests for comprehensive coverage."""

    @pytest.mark.parametrize(
        "job_city,preferred,is_remote,expected",
        [
            # Matching cases
            ("Bangalore", ["Bangalore"], False, 1.0),
            ("bangalore", ["Bangalore"], False, 1.0),
            ("  Bangalore  ", ["bangalore"], False, 1.0),
            ("Bangalore", ["Delhi", "Bangalore", "Pune"], False, 1.0),
            # Remote cases (no match)
            ("Mumbai", ["Bangalore"], True, 0.8),
            (None, ["Bangalore"], True, 0.8),
            ("ANY", [], True, 0.8),
            # No match cases
            ("Mumbai", ["Bangalore"], False, 0.0),
            (None, ["Bangalore"], False, 0.0),
            ("Bangalore", [], False, 0.0),
            # Edge cases
            ("", ["Bangalore"], False, 0.0),
            ("   ", ["Bangalore"], False, 0.0),
        ],
    )
    def test_location_score_comprehensive(
        self, job_city, preferred, is_remote, expected
    ):
        """Comprehensive parametrized test of location_score behavior."""
        assert location_score(job_city, preferred, is_remote) == expected
