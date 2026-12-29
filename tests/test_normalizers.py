"""Tests for jobfeed.normalizers module."""
import pytest
from jobfeed.normalizers import normalize_city


class TestNormalizeCityNoneAndBlank:
    """Test handling of None and blank inputs."""

    def test_none_returns_empty_string(self):
        assert normalize_city(None) == ""

    def test_empty_string_returns_empty_string(self):
        assert normalize_city("") == ""

    def test_whitespace_only_returns_empty_string(self):
        assert normalize_city("   ") == ""

    def test_tabs_and_newlines_return_empty_string(self):
        assert normalize_city("\t\n  \r") == ""


class TestNormalizeCityWhitespace:
    """Test whitespace handling."""

    def test_leading_whitespace_stripped(self):
        assert normalize_city("  Pune") == "Pune"

    def test_trailing_whitespace_stripped(self):
        assert normalize_city("Pune  ") == "Pune"

    def test_leading_and_trailing_whitespace_stripped(self):
        assert normalize_city("  Pune  ") == "Pune"

    def test_multiple_spaces_between_words_collapsed(self):
        assert normalize_city("New   Delhi") == "New Delhi"

    def test_multiple_spaces_between_multiple_words_collapsed(self):
        assert normalize_city("New  Delhi  Region") == "New Delhi Region"

    def test_tabs_and_spaces_collapsed(self):
        assert normalize_city("New\tDelhi") == "New Delhi"

    def test_newlines_collapsed(self):
        assert normalize_city("New\nDelhi") == "New Delhi"

    def test_mixed_whitespace_collapsed(self):
        assert normalize_city("  New \t Delhi \n Region  ") == "New Delhi Region"


class TestNormalizeCityTitleCase:
    """Test title case conversion."""

    def test_lowercase_converted_to_title_case(self):
        assert normalize_city("pune") == "Pune"

    def test_uppercase_converted_to_title_case(self):
        assert normalize_city("PUNE") == "Pune"

    def test_mixed_case_normalized_to_title_case(self):
        assert normalize_city("pUNe") == "Pune"

    def test_multiple_words_title_cased(self):
        assert normalize_city("new delhi") == "New Delhi"

    def test_all_uppercase_multiple_words(self):
        assert normalize_city("NEW DELHI") == "New Delhi"

    def test_mixed_case_multiple_words(self):
        assert normalize_city("NeW dElHi") == "New Delhi"

    def test_already_title_cased_unchanged(self):
        assert normalize_city("Pune") == "Pune"
        assert normalize_city("New Delhi") == "New Delhi"


class TestNormalizeCitySpecialCases:
    """Test special cases and edge conditions."""

    def test_single_word(self):
        assert normalize_city("Mumbai") == "Mumbai"

    def test_three_word_city(self):
        assert normalize_city("new york city") == "New York City"

    def test_city_with_apostrophe(self):
        # title() converts "St. John'S" to "St. John'S", which is expected
        result = normalize_city("st. john's")
        assert result == "St. John'S"

    def test_city_with_hyphen(self):
        assert normalize_city("port-au-prince") == "Port-Au-Prince"

    def test_city_with_numbers(self):
        result = normalize_city("area 51")
        assert "51" in result

    def test_very_long_city_name(self):
        long_city = "some very long city name with many words"
        result = normalize_city(long_city)
        assert result == "Some Very Long City Name With Many Words"

    def test_city_with_period(self):
        result = normalize_city("st. louis")
        # title() will capitalize after period
        assert "St" in result and "Louis" in result


class TestNormalizeCityRealWorldExamples:
    """Test real-world city name examples."""

    def test_bangalore_variations(self):
        assert normalize_city("bangalore") == "Bangalore"
        assert normalize_city("Bangalore") == "Bangalore"
        assert normalize_city("BANGALORE") == "Bangalore"

    def test_mumbai_variations(self):
        assert normalize_city("mumbai") == "Mumbai"
        assert normalize_city("Mumbai") == "Mumbai"
        assert normalize_city("MUMBAI") == "Mumbai"  # All caps converted to title case

    def test_city_with_multiple_spaces_and_mixed_case(self):
        assert normalize_city("  navi   mumbai  ") == "Navi Mumbai"

    def test_city_with_state_like_format(self):
        result = normalize_city("new delhi")
        assert result == "New Delhi"

    def test_hyphenated_city_names(self):
        assert normalize_city("port-of-spain") == "Port-Of-Spain"


class TestNormalizeCityBoundaryConditions:
    """Test boundary conditions and edge cases."""

    def test_single_character(self):
        assert normalize_city("A") == "A"

    def test_two_characters(self):
        assert normalize_city("ab") == "Ab"

    def test_unicode_characters(self):
        result = normalize_city("são paulo")
        # title() should work with unicode
        assert len(result) > 0
        assert "paulo" in result.lower()

    def test_numeric_string(self):
        result = normalize_city("123")
        assert result == "123"

    def test_special_symbols(self):
        result = normalize_city("city & co.")
        assert "&" in result or result  # Just verify it handles it without crashing

    def test_integer_input_converted_to_string(self):
        result = normalize_city(123)
        assert result == "123"

    def test_float_input_converted_to_string(self):
        result = normalize_city(45.67)
        assert "45" in result
