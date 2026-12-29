"""Tests for company name normalization utilities."""
import pytest
from jobfeed.company_utils import normalize_company


class TestNormalizeCompanyNone:
    """Tests for None inputs."""

    def test_none_returns_empty_string(self):
        assert normalize_company(None) == ""


class TestNormalizeCompanyBlank:
    """Tests for blank/whitespace-only inputs."""

    def test_empty_string_returns_empty(self):
        assert normalize_company("") == ""

    def test_single_space_returns_empty(self):
        assert normalize_company(" ") == ""

    def test_multiple_spaces_return_empty(self):
        assert normalize_company("   ") == ""

    def test_tabs_and_newlines_return_empty(self):
        assert normalize_company("\t\n  ") == ""


class TestNormalizeCompanyWhitespace:
    """Tests for whitespace handling."""

    def test_leading_whitespace_stripped(self):
        assert normalize_company("  Acme Corp") == "Acme Corp"

    def test_trailing_whitespace_stripped(self):
        assert normalize_company("Acme Corp  ") == "Acme Corp"

    def test_leading_and_trailing_whitespace_stripped(self):
        assert normalize_company("  Acme Corp  ") == "Acme Corp"

    def test_multiple_internal_spaces_collapsed(self):
        assert normalize_company("Acme  Corp") == "Acme Corp"

    def test_many_internal_spaces_collapsed(self):
        assert normalize_company("Acme    Corp    Inc") == "Acme Corp Inc"

    def test_tabs_converted_to_single_space(self):
        assert normalize_company("Acme\tCorp") == "Acme Corp"

    def test_newlines_converted_to_single_space(self):
        assert normalize_company("Acme\nCorp") == "Acme Corp"

    def test_mixed_whitespace_collapsed(self):
        assert normalize_company("  Acme  \t  Corp  \n  Inc  ") == "Acme Corp Inc"


class TestNormalizeCompanyPunctuation:
    """Tests for trailing punctuation removal."""

    def test_trailing_dot_removed(self):
        assert normalize_company("Acme Corp.") == "Acme Corp"

    def test_trailing_comma_removed(self):
        assert normalize_company("Acme Corp,") == "Acme Corp"

    def test_multiple_trailing_dots_removed(self):
        assert normalize_company("Acme Corp..") == "Acme Corp"

    def test_multiple_trailing_commas_removed(self):
        assert normalize_company("Acme Corp,,") == "Acme Corp"

    def test_mixed_trailing_punctuation_removed(self):
        assert normalize_company("Acme Corp.,") == "Acme Corp"

    def test_internal_punctuation_preserved(self):
        assert normalize_company("O'Reilly & Associates") == "O'Reilly & Associates"

    def test_internal_dots_preserved(self):
        # Dots that are not trailing (followed by more text) are preserved
        assert normalize_company("Acme Inc. Corp") == "Acme Inc. Corp"


class TestNormalizeCompanyHappyPath:
    """Tests for typical company names."""

    def test_simple_name(self):
        assert normalize_company("Acme Corp") == "Acme Corp"

    def test_name_with_capitals(self):
        assert normalize_company("ACME CORP") == "ACME CORP"

    def test_name_with_mixed_case(self):
        assert normalize_company("AcMe CoRp") == "AcMe CoRp"

    def test_name_with_numbers(self):
        assert normalize_company("Company 123") == "Company 123"

    def test_name_with_special_characters(self):
        assert normalize_company("Tech & Co.") == "Tech & Co"

    def test_hyphenated_name(self):
        assert normalize_company("Tech-Labs") == "Tech-Labs"


class TestNormalizeCompanyComplex:
    """Tests for complex scenarios combining multiple rules."""

    def test_leading_trailing_and_internal_whitespace(self):
        # Whitespace before trailing punctuation is also stripped
        assert normalize_company("  Acme  Corp  .") == "Acme Corp"

    def test_multiple_spaces_with_trailing_comma(self):
        assert normalize_company("Tech    Labs,") == "Tech Labs"

    def test_tabs_newlines_with_trailing_punctuation(self):
        # Mixed whitespace and punctuation handled correctly
        assert normalize_company("  Acme\n\tCorp  .") == "Acme Corp"

    def test_full_example_from_docstring(self):
        assert normalize_company("  Acme  Corp  ") == "Acme Corp"


class TestNormalizeCompanyEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_single_character(self):
        assert normalize_company("A") == "A"

    def test_single_character_with_whitespace(self):
        assert normalize_company("  A  ") == "A"

    def test_single_character_with_dot(self):
        assert normalize_company("A.") == "A"

    def test_only_punctuation_with_whitespace(self):
        assert normalize_company("  .  ,  ") == ""

    def test_unicode_characters(self):
        assert normalize_company("Société Générale") == "Société Générale"

    def test_unicode_with_trailing_dot(self):
        assert normalize_company("Société Générale.") == "Société Générale"


@pytest.mark.parametrize(
    "input_name,expected",
    [
        (None, ""),
        ("", ""),
        ("Acme", "Acme"),
        ("Acme Corp", "Acme Corp"),
        ("  Acme Corp  ", "Acme Corp"),
        ("Acme  Corp", "Acme Corp"),
        ("Acme Corp.", "Acme Corp"),
        ("Acme Corp,", "Acme Corp"),
        ("Acme Corp.,", "Acme Corp"),
        ("  Acme  Corp  .", "Acme Corp"),
        ("Tech & Innovation.", "Tech & Innovation"),
        ("O'Reilly Media", "O'Reilly Media"),
    ],
)
def test_normalize_company_parametrized(input_name, expected):
    """Parametrized test covering various scenarios."""
    assert normalize_company(input_name) == expected
