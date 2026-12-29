"""Tests for jobfeed.normalizers module."""
import pytest
from jobfeed.normalizers import normalize_city


class TestNormalizeCity:
    """Test suite for the normalize_city function."""

    # === Happy Path Tests ===
    def test_simple_city_name(self):
        """Test normalization of a simple city name."""
        assert normalize_city("bangalore") == "Bangalore"

    def test_city_with_multiple_words(self):
        """Test normalization of multi-word city names."""
        assert normalize_city("new delhi") == "New Delhi"
        assert normalize_city("san francisco") == "San Francisco"

    def test_already_title_cased(self):
        """Test that already title-cased cities are preserved correctly."""
        assert normalize_city("Bangalore") == "Bangalore"
        assert normalize_city("New York") == "New York"

    def test_all_uppercase(self):
        """Test that all-uppercase cities are converted to title case."""
        assert normalize_city("BANGALORE") == "Bangalore"
        assert normalize_city("NEW DELHI") == "New Delhi"

    def test_all_lowercase(self):
        """Test that all-lowercase cities are converted to title case."""
        assert normalize_city("bangalore") == "Bangalore"
        assert normalize_city("new delhi") == "New Delhi"

    # === None and Empty Input Tests ===
    def test_none_input(self):
        """Test that None input returns empty string."""
        assert normalize_city(None) == ""

    def test_empty_string(self):
        """Test that empty string returns empty string."""
        assert normalize_city("") == ""

    def test_blank_string(self):
        """Test that string with only spaces returns empty string."""
        assert normalize_city("   ") == ""

    def test_whitespace_only_tabs_and_newlines(self):
        """Test that string with tabs and newlines only returns empty string."""
        assert normalize_city("\t\n  ") == ""

    # === Whitespace Handling Tests ===
    def test_leading_whitespace_removed(self):
        """Test that leading whitespace is stripped."""
        assert normalize_city("  bangalore") == "Bangalore"
        assert normalize_city("\tbangalore") == "Bangalore"

    def test_trailing_whitespace_removed(self):
        """Test that trailing whitespace is stripped."""
        assert normalize_city("bangalore  ") == "Bangalore"
        assert normalize_city("bangalore\t") == "Bangalore"

    def test_leading_and_trailing_whitespace_removed(self):
        """Test that both leading and trailing whitespace are stripped."""
        assert normalize_city("  bangalore  ") == "Bangalore"
        assert normalize_city("\t  new delhi  \n") == "New Delhi"

    def test_internal_whitespace_collapsed_to_single_space(self):
        """Test that multiple internal spaces collapse to single space."""
        assert normalize_city("new   delhi") == "New Delhi"
        assert normalize_city("san    francisco") == "San Francisco"

    def test_internal_tabs_and_newlines_collapsed(self):
        """Test that tabs and newlines in the middle are collapsed to single spaces."""
        assert normalize_city("new\t\tdelhi") == "New Delhi"
        assert normalize_city("san\nfrancisco") == "San Francisco"
        assert normalize_city("los\t\n  angeles") == "Los Angeles"

    def test_mixed_internal_whitespace(self):
        """Test complex whitespace scenarios with mixed whitespace types."""
        assert normalize_city("  new  \t  delhi  \n ") == "New Delhi"
        assert normalize_city("\t  san \n francisco  ") == "San Francisco"

    # === Title Case Conversion Tests ===
    def test_title_case_conversion(self):
        """Test that title case is applied correctly."""
        assert normalize_city("bangalore") == "Bangalore"
        assert normalize_city("new delhi") == "New Delhi"
        assert normalize_city("los angeles") == "Los Angeles"

    def test_title_case_with_mixed_input(self):
        """Test title case applied to mixed case input."""
        assert normalize_city("baNGAlore") == "Bangalore"
        assert normalize_city("NeW DeLhI") == "New Delhi"

    def test_title_case_with_numbers(self):
        """Test title case with numbers in city name."""
        # Numbers should remain as-is
        assert normalize_city("area 51") == "Area 51"
        assert normalize_city("zone 2") == "Zone 2"

    # === Edge Cases ===
    def test_city_name_with_apostrophe(self):
        """Test city names containing apostrophes."""
        assert normalize_city("saint paul") == "Saint Paul"
        assert normalize_city("l'isle") == "L'Isle"

    def test_city_name_with_hyphens(self):
        """Test city names with hyphens."""
        assert normalize_city("port-au-prince") == "Port-Au-Prince"
        assert normalize_city("les-miserables") == "Les-Miserables"

    def test_single_character_city(self):
        """Test that single character inputs are handled."""
        assert normalize_city("x") == "X"
        assert normalize_city("a") == "A"

    def test_single_word_long_city(self):
        """Test single-word city names."""
        assert normalize_city("tokyo") == "Tokyo"
        assert normalize_city("paris") == "Paris"

    # === Boundary Tests ===
    def test_very_long_city_name(self):
        """Test very long city name."""
        long_name = "a" * 100
        # title() capitalizes first letter, rest remain lowercase
        assert normalize_city(long_name) == "A" + "a" * 99

    def test_many_words_city(self):
        """Test city with many words."""
        assert normalize_city("some very long city name") == "Some Very Long City Name"

    @pytest.mark.parametrize(
        "input_value,expected",
        [
            (None, ""),
            ("", ""),
            ("   ", ""),
            ("bangalore", "Bangalore"),
            ("  bangalore  ", "Bangalore"),
            ("new delhi", "New Delhi"),
            ("  new   delhi  ", "New Delhi"),
            ("NEW DELHI", "New Delhi"),
            ("new DELHI", "New Delhi"),
            ("SAN FRANCISCO", "San Francisco"),
            ("  san  \t  francisco  \n", "San Francisco"),
            ("a", "A"),
            ("ab cd ef", "Ab Cd Ef"),
        ],
    )
    def test_normalize_city_parametrized(self, input_value, expected):
        """Parametrized test covering diverse scenarios."""
        assert normalize_city(input_value) == expected
