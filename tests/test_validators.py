import pytest
from jobfeed.validators import is_valid_job


class TestIsValidJobHappyPath:
    """Test cases for valid jobs."""

    def test_valid_job_with_title_and_company(self):
        job = {"title": "Software Engineer", "company": "Acme Corp"}
        assert is_valid_job(job) is True

    def test_valid_job_with_extra_fields(self):
        job = {
            "title": "Data Analyst",
            "company": "Tech Inc",
            "city": "Bangalore",
            "experience": "0-2 years",
            "url": "https://example.com/jobs/1",
        }
        assert is_valid_job(job) is True

    def test_valid_job_with_whitespace_stripped(self):
        job = {"title": "  Developer  ", "company": "  StartUp Ltd  "}
        assert is_valid_job(job) is True

    def test_valid_job_with_single_char_title_and_company(self):
        job = {"title": "A", "company": "B"}
        assert is_valid_job(job) is True

    def test_valid_job_with_long_title_and_company(self):
        job = {
            "title": "Senior Full Stack Engineer with 10+ years experience",
            "company": "Very Long Company Name Inc Ltd Corp",
        }
        assert is_valid_job(job) is True

    def test_valid_job_with_special_characters(self):
        job = {"title": "C++ & C# Developer", "company": "Company @ Co."}
        assert is_valid_job(job) is True


class TestIsValidJobInvalidInput:
    """Test cases for invalid input types."""

    def test_job_is_not_dict_none(self):
        assert is_valid_job(None) is False

    def test_job_is_not_dict_string(self):
        assert is_valid_job("not a dict") is False

    def test_job_is_not_dict_list(self):
        assert is_valid_job(["title", "company"]) is False

    def test_job_is_not_dict_int(self):
        assert is_valid_job(123) is False

    def test_job_is_not_dict_bool(self):
        assert is_valid_job(True) is False

    def test_job_is_not_dict_float(self):
        assert is_valid_job(1.5) is False


class TestIsValidJobMissingFields:
    """Test cases for missing or invalid fields."""

    def test_job_missing_title(self):
        job = {"company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_missing_company(self):
        job = {"title": "Software Engineer"}
        assert is_valid_job(job) is False

    def test_job_missing_both_title_and_company(self):
        job = {"city": "Bangalore", "experience": "0-2 years"}
        assert is_valid_job(job) is False

    def test_job_with_none_title(self):
        job = {"title": None, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_none_company(self):
        job = {"title": "Software Engineer", "company": None}
        assert is_valid_job(job) is False

    def test_job_with_both_none(self):
        job = {"title": None, "company": None}
        assert is_valid_job(job) is False


class TestIsValidJobEmptyStrings:
    """Test cases for empty and whitespace-only strings."""

    def test_job_with_empty_title(self):
        job = {"title": "", "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_empty_company(self):
        job = {"title": "Software Engineer", "company": ""}
        assert is_valid_job(job) is False

    def test_job_with_both_empty(self):
        job = {"title": "", "company": ""}
        assert is_valid_job(job) is False

    def test_job_with_whitespace_only_title(self):
        job = {"title": "   ", "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_whitespace_only_company(self):
        job = {"title": "Software Engineer", "company": "\t\n  "}
        assert is_valid_job(job) is False

    def test_job_with_both_whitespace_only(self):
        job = {"title": "  \t  ", "company": "\n\n"}
        assert is_valid_job(job) is False


class TestIsValidJobInvalidFieldTypes:
    """Test cases for fields with invalid types."""

    def test_job_with_int_title(self):
        job = {"title": 123, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_int_company(self):
        job = {"title": "Software Engineer", "company": 456}
        assert is_valid_job(job) is False

    def test_job_with_list_title(self):
        job = {"title": ["Software", "Engineer"], "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_list_company(self):
        job = {"title": "Software Engineer", "company": ["Acme", "Corp"]}
        assert is_valid_job(job) is False

    def test_job_with_dict_title(self):
        job = {"title": {"role": "Engineer"}, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_dict_company(self):
        job = {"title": "Software Engineer", "company": {"name": "Acme"}}
        assert is_valid_job(job) is False

    def test_job_with_bool_title(self):
        job = {"title": True, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_bool_company(self):
        job = {"title": "Software Engineer", "company": False}
        assert is_valid_job(job) is False

    def test_job_with_float_title(self):
        job = {"title": 1.5, "company": "Acme Corp"}
        assert is_valid_job(job) is False

    def test_job_with_float_company(self):
        job = {"title": "Software Engineer", "company": 2.5}
        assert is_valid_job(job) is False


class TestIsValidJobBoundaryAndEdgeCases:
    """Test boundary and edge cases."""

    def test_valid_job_with_tabs_and_newlines(self):
        job = {"title": "\tSoftware Engineer\n", "company": "  Acme\tCorp  "}
        assert is_valid_job(job) is True

    def test_valid_job_with_numbers_in_strings(self):
        job = {"title": "C++ Developer", "company": "2020 Innovations"}
        assert is_valid_job(job) is True

    def test_valid_job_with_unicode_characters(self):
        job = {"title": "工程师", "company": "公司"}
        assert is_valid_job(job) is True

    def test_job_empty_dict(self):
        job = {}
        assert is_valid_job(job) is False

    def test_valid_job_with_many_extra_fields(self):
        job = {
            "id": "job_123",
            "title": "Engineer",
            "company": "Corp",
            "city": "SF",
            "experience": "2-4 years",
            "posted_on": "2026-12-29",
            "url": "https://example.com",
            "salary": "100k-150k",
            "description": "Some description",
            "skills": ["Python", "JavaScript"],
        }
        assert is_valid_job(job) is True


@pytest.mark.parametrize(
    "job,expected",
    [
        ({"title": "Dev", "company": "Corp"}, True),
        ({"title": "  Dev  ", "company": "  Corp  "}, True),
        ({"title": "", "company": "Corp"}, False),
        ({"title": "Dev", "company": ""}, False),
        ({"title": None, "company": "Corp"}, False),
        ({"title": "Dev", "company": None}, False),
        ({"title": "   ", "company": "Corp"}, False),
        ({"title": "Dev", "company": "\t\n"}, False),
        ({"title": 123, "company": "Corp"}, False),
        ({"title": "Dev", "company": 456}, False),
        (None, False),
        ("not a dict", False),
        ([], False),
        ({}, False),
    ],
)
def test_is_valid_job_parametrized(job, expected):
    """Parametrized test covering a range of valid and invalid inputs."""
    assert is_valid_job(job) is expected
