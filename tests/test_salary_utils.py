"""Unit tests for jobfeed.salary_utils module."""
import pytest
from jobfeed.salary_utils import parse_min_salary


class TestParseMinSalary:
    """Test suite for parse_min_salary function."""

    # Happy path tests
    def test_simple_salary_no_comma(self):
        """Test parsing a simple salary without commas."""
        assert parse_min_salary("50000") == 50000

    def test_salary_with_single_comma(self):
        """Test parsing a salary with a single comma."""
        assert parse_min_salary("50,000") == 50000

    def test_salary_with_multiple_commas(self):
        """Test parsing a salary with multiple commas."""
        assert parse_min_salary("1,00,000") == 100000

    def test_salary_range_returns_first_number(self):
        """Test that a salary range returns the first number."""
        assert parse_min_salary("50,000-75,000") == 50000

    def test_salary_range_with_text(self):
        """Test that a salary range with text returns the first number."""
        assert parse_min_salary("50,000 to 75,000") == 50000

    # Edge cases
    def test_none_input(self):
        """Test that None input returns None."""
        assert parse_min_salary(None) is None

    def test_empty_string(self):
        """Test that empty string returns None."""
        assert parse_min_salary("") is None

    def test_whitespace_only(self):
        """Test that whitespace-only string returns None."""
        assert parse_min_salary("   ") is None
        assert parse_min_salary("\t") is None
        assert parse_min_salary("\n") is None

    # No digits cases
    def test_no_digits(self):
        """Test that string with no digits returns None."""
        assert parse_min_salary("salary unknown") is None

    def test_text_with_no_numbers(self):
        """Test that text without numbers returns None."""
        assert parse_min_salary("competitive") is None

    # Boundary cases
    def test_single_digit(self):
        """Test parsing a single digit."""
        assert parse_min_salary("5") == 5

    def test_zero(self):
        """Test parsing zero."""
        assert parse_min_salary("0") == 0

    def test_large_number(self):
        """Test parsing a large salary."""
        assert parse_min_salary("10,00,000") == 1000000

    # Formats with currency and symbols
    def test_salary_with_currency_prefix(self):
        """Test parsing salary with currency prefix."""
        assert parse_min_salary("$ 50,000") == 50000

    def test_salary_with_rupee_symbol(self):
        """Test parsing salary with rupee symbol."""
        assert parse_min_salary("₹ 50,000") == 50000

    def test_salary_with_text_prefix(self):
        """Test parsing salary with text prefix."""
        assert parse_min_salary("Annual: 50,000") == 50000

    # Multiple numbers - should return first
    def test_multiple_numbers_returns_first(self):
        """Test that multiple numbers returns the first one."""
        assert parse_min_salary("2 years, 50,000 salary") == 2

    def test_range_with_dash_separator(self):
        """Test parsing salary range with dash separator."""
        assert parse_min_salary("50000-75000") == 50000

    # Whitespace handling
    def test_leading_whitespace(self):
        """Test parsing salary with leading whitespace."""
        assert parse_min_salary("   50,000") == 50000

    def test_trailing_whitespace(self):
        """Test parsing salary with trailing whitespace."""
        assert parse_min_salary("50,000   ") == 50000

    def test_whitespace_around_number(self):
        """Test parsing salary with whitespace around number."""
        assert parse_min_salary("  50 , 000  ") == 50


@pytest.mark.parametrize(
    "salary,expected",
    [
        ("30000", 30000),
        ("30,000", 30000),
        ("50,000-60,000", 50000),
        ("25,00,000", 2500000),
        (None, None),
        ("", None),
        ("no salary info", None),
        ("$100,000", 100000),
    ],
)
def test_parse_min_salary_parametrized(salary, expected):
    """Parametrized test for various salary formats."""
    assert parse_min_salary(salary) == expected
