"""Unit tests for salary statistics module."""
import pytest
from jobfeed.salary_stats import average_min_salary
from jobfeed.salary_utils import parse_min_salary
from jobfeed.company_utils import normalize_company


class TestParseMinSalary:
    """Tests for parse_min_salary utility function."""

    def test_single_number_lpa(self):
        assert parse_min_salary("15 LPA") == 15
        assert parse_min_salary("20 lpa") == 20
        assert parse_min_salary("15LPA") == 15

    def test_salary_range_lpa(self):
        assert parse_min_salary("15-20 LPA") == 15
        assert parse_min_salary("10-15 lpa") == 10
        assert parse_min_salary("5 to 8 LPA") == 5

    def test_indian_format_numbers(self):
        assert parse_min_salary("15,00,000") == 1500000
        assert parse_min_salary("20,50,000") == 2050000

    def test_decimal_salaries(self):
        assert parse_min_salary("15.5 LPA") == 16  # Rounds to nearest
        assert parse_min_salary("14.4 LPA") == 14

    def test_plain_numbers(self):
        assert parse_min_salary("15") == 15
        assert parse_min_salary("100") == 100

    def test_various_currencies(self):
        assert parse_min_salary("15 lakhs") == 15
        assert parse_min_salary("15 lac") == 15
        assert parse_min_salary("15 rupees") == 15

    def test_whitespace_handling(self):
        assert parse_min_salary("  15 LPA  ") == 15
        assert parse_min_salary(" 20-25 LPA ") == 20

    def test_none_and_empty(self):
        assert parse_min_salary(None) is None
        assert parse_min_salary("") is None
        assert parse_min_salary("   ") is None

    def test_no_salary_found(self):
        assert parse_min_salary("No salary mentioned") is None
        assert parse_min_salary("competitive") is None
        assert parse_min_salary("LPA") is None


class TestNormalizeCompany:
    """Tests for normalize_company utility function."""

    def test_basic_normalization(self):
        assert normalize_company("Acme Labs") == "Acme Labs"
        assert normalize_company("GOOGLE") == "GOOGLE"

    def test_whitespace_collapse(self):
        assert normalize_company("  Acme   Labs  ") == "Acme Labs"
        assert normalize_company("Company\n  Name") == "Company Name"

    def test_none_and_empty(self):
        assert normalize_company(None) == ""
        assert normalize_company("") == ""
        assert normalize_company("   ") == ""


class TestAverageMinSalary:
    """Tests for average_min_salary function."""

    def test_single_job_with_salary_and_company(self):
        jobs = [{"company": "Acme", "salary": "15 LPA"}]
        assert average_min_salary(jobs) == 15

    def test_multiple_jobs_average(self):
        jobs = [
            {"company": "Acme", "salary": "10 LPA"},
            {"company": "Beta", "salary": "20 LPA"},
        ]
        assert average_min_salary(jobs) == 15

    def test_average_with_rounding(self):
        jobs = [
            {"company": "A", "salary": "10 LPA"},
            {"company": "B", "salary": "11 LPA"},
            {"company": "C", "salary": "12 LPA"},
        ]
        # (10 + 11 + 12) / 3 = 11
        assert average_min_salary(jobs) == 11

    def test_average_rounds_half_up(self):
        jobs = [
            {"company": "A", "salary": "10 LPA"},
            {"company": "B", "salary": "11 LPA"},
        ]
        # (10 + 11) / 2 = 10.5 -> rounds to 10
        assert average_min_salary(jobs) == 10

    def test_filters_jobs_without_company(self):
        jobs = [
            {"company": "Acme", "salary": "10 LPA"},
            {"salary": "20 LPA"},  # No company
            {"company": "", "salary": "30 LPA"},  # Empty company
        ]
        # Only first job is counted: average = 10
        assert average_min_salary(jobs) == 10

    def test_filters_jobs_without_salary(self):
        jobs = [
            {"company": "Acme", "salary": "10 LPA"},
            {"company": "Beta"},  # No salary
            {"company": "Gamma", "salary": "20 LPA"},
        ]
        # Only jobs with salary: (10 + 20) / 2 = 15
        assert average_min_salary(jobs) == 15

    def test_filters_jobs_with_whitespace_company(self):
        jobs = [
            {"company": "Acme", "salary": "10 LPA"},
            {"company": "   ", "salary": "20 LPA"},  # Whitespace-only
            {"company": "Beta", "salary": "20 LPA"},
        ]
        # Only Acme and Beta: (10 + 20) / 2 = 15
        assert average_min_salary(jobs) == 15

    def test_mixed_salary_formats(self):
        jobs = [
            {"company": "A", "salary": "15-20 LPA"},  # Takes min: 15
            {"company": "B", "salary": "10 LPA"},
            {"company": "C", "salary": "20,00,000"},  # Indian format: 2000000
        ]
        # (15 + 10 + 2000000) / 3 = 666675
        assert average_min_salary(jobs) == 666675

    def test_ignores_non_dict_items(self):
        jobs = [
            {"company": "A", "salary": "10 LPA"},
            "not a dict",
            {"company": "B", "salary": "20 LPA"},
            None,
        ]
        # Only dicts with valid data: (10 + 20) / 2 = 15
        assert average_min_salary(jobs) == 15

    def test_empty_list_returns_none(self):
        assert average_min_salary([]) is None

    def test_no_valid_jobs_returns_none(self):
        jobs = [
            {"salary": "10 LPA"},  # No company
            {"company": "Acme"},  # No salary
            {"company": "", "salary": "20 LPA"},  # Empty company
        ]
        assert average_min_salary(jobs) is None

    def test_non_list_input_returns_none(self):
        assert average_min_salary(None) is None
        assert average_min_salary("not a list") is None
        assert average_min_salary({"key": "value"}) is None

    def test_jobs_with_none_salary(self):
        jobs = [
            {"company": "A", "salary": None},
            {"company": "B", "salary": "20 LPA"},
        ]
        # Only B is counted: average = 20
        assert average_min_salary(jobs) == 20

    def test_jobs_missing_salary_key(self):
        jobs = [
            {"company": "A"},  # Missing salary key
            {"company": "B", "salary": "30 LPA"},
        ]
        # Only B is counted: average = 30
        assert average_min_salary(jobs) == 30

    def test_case_insensitive_company(self):
        jobs = [
            {"company": "ACME", "salary": "10 LPA"},
            {"company": "acme", "salary": "20 LPA"},  # Different case
        ]
        # Both are non-empty after normalization: (10 + 20) / 2 = 15
        assert average_min_salary(jobs) == 15

    def test_large_number_handling(self):
        jobs = [
            {"company": "A", "salary": "50,00,000"},
            {"company": "B", "salary": "60,00,000"},
        ]
        # (5000000 + 6000000) / 2 = 5500000
        assert average_min_salary(jobs) == 5500000
