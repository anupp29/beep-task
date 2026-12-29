"""Tests for jobfeed validators."""
import pytest
from jobfeed.validators import is_valid_job


class TestIsValidJob:
    """Tests for is_valid_job function."""

    def test_valid_job_with_basic_fields(self):
        """Test that a valid job with title and company returns True."""
        job = {"title": "Frontend Developer", "company": "Acme Corp"}
        assert is_valid_job(job) is True

    def test_valid_job_with_extra_fields(self):
        """Test that a valid job with extra fields returns True."""
        job = {
            "id": "J001",
            "title": "Senior Developer",
            "company": "Tech Inc",
            "city": "bangalore",
            "experience": "2-3 years",
            "posted_on": "2026-12-01",
            "url": "https://example.com/jobs/1",
        }
        assert is_valid_job(job) is True

    def test_valid_job_with_whitespace_in_title_and_company(self):
        """Test that a job with whitespace around title/company is valid."""
        job = {"title": "  Data Analyst  ", "company": "  StartUp LLC  "}
        assert is_valid_job(job) is True

    def test_job_with_empty_title(self):
        """Test that a job with empty title returns False."""
        job = {"title": "", "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_empty_company(self):
        """Test that a job with empty company returns False."""
        job = {"title": "Developer", "company": ""}
        assert is_valid_job(job) is False

    def test_job_with_both_empty(self):
        """Test that a job with both empty title and company returns False."""
        job = {"title": "", "company": ""}
        assert is_valid_job(job) is False

    def test_job_with_whitespace_only_title(self):
        """Test that a job with whitespace-only title returns False."""
        job = {"title": "   ", "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_whitespace_only_company(self):
        """Test that a job with whitespace-only company returns False."""
        job = {"title": "Developer", "company": "   "}
        assert is_valid_job(job) is False

    def test_job_with_tabs_and_newlines_in_title(self):
        """Test that a job with only whitespace chars (tabs, newlines) in title returns False."""
        job = {"title": "\t\n\r", "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_missing_title_key(self):
        """Test that a job missing title key returns False."""
        job = {"company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_missing_company_key(self):
        """Test that a job missing company key returns False."""
        job = {"title": "Developer"}
        assert is_valid_job(job) is False

    def test_job_with_none_title(self):
        """Test that a job with None title returns False."""
        job = {"title": None, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_none_company(self):
        """Test that a job with None company returns False."""
        job = {"title": "Developer", "company": None}
        assert is_valid_job(job) is False

    def test_job_with_integer_title(self):
        """Test that a job with integer title returns False."""
        job = {"title": 123, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_integer_company(self):
        """Test that a job with integer company returns False."""
        job = {"title": "Developer", "company": 456}
        assert is_valid_job(job) is False

    def test_job_with_list_title(self):
        """Test that a job with list title returns False."""
        job = {"title": ["Developer"], "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_dict_company(self):
        """Test that a job with dict company returns False."""
        job = {"title": "Developer", "company": {"name": "Acme"}}
        assert is_valid_job(job) is False

    def test_not_a_dict_string(self):
        """Test that a string input returns False."""
        assert is_valid_job("not a dict") is False

    def test_not_a_dict_list(self):
        """Test that a list input returns False."""
        assert is_valid_job(["title", "company"]) is False

    def test_not_a_dict_none(self):
        """Test that None input returns False."""
        assert is_valid_job(None) is False

    def test_not_a_dict_integer(self):
        """Test that an integer input returns False."""
        assert is_valid_job(123) is False

    def test_not_a_dict_tuple(self):
        """Test that a tuple input returns False."""
        assert is_valid_job(("title", "company")) is False

    def test_empty_dict(self):
        """Test that an empty dict returns False."""
        assert is_valid_job({}) is False

    def test_valid_job_with_unicode_title_and_company(self):
        """Test that a job with unicode characters in title/company is valid."""
        job = {"title": "Développeur Frontend", "company": "Société Générale"}
        assert is_valid_job(job) is True

    def test_valid_job_with_special_characters(self):
        """Test that a job with special characters in title/company is valid."""
        job = {"title": "C++ Developer (Senior)", "company": "Tech & Co."}
        assert is_valid_job(job) is True

    def test_valid_job_with_leading_trailing_newlines_in_title(self):
        """Test that a job with leading/trailing newlines that are stripped is valid."""
        job = {"title": "\nFrontend Developer\n", "company": "Acme"}
        assert is_valid_job(job) is True

    def test_job_with_boolean_title(self):
        """Test that a job with boolean title returns False."""
        job = {"title": True, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_float_company(self):
        """Test that a job with float company returns False."""
        job = {"title": "Developer", "company": 123.45}
        assert is_valid_job(job) is False
