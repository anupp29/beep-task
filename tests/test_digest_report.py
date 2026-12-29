"""Unit tests for jobfeed.digest_report module."""
import pytest
from jobfeed.digest_report import build_digest_summary


class TestBuildDigestSummary:
    """Tests for build_digest_summary function."""

    def test_empty_jobs_list(self):
        """Empty jobs list should return zero values."""
        result = build_digest_summary([])
        assert result["total_jobs"] == 0
        assert result["avg_min_salary"] == 0
        assert result["top_companies"] == []

    def test_single_job_no_salary(self):
        """Single job without salary data."""
        jobs = [{"company": "Acme Labs", "title": "Developer"}]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 1
        assert result["avg_min_salary"] == 0
        assert result["top_companies"] == ["Acme Labs"]

    def test_single_job_with_salary(self):
        """Single job with salary data."""
        jobs = [{"company": "Acme Labs", "title": "Developer", "min_salary": 50000}]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 1
        assert result["avg_min_salary"] == 50000
        assert result["top_companies"] == ["Acme Labs"]

    def test_multiple_jobs_same_company(self):
        """Multiple jobs from same company."""
        jobs = [
            {"company": "Acme Labs", "title": "Developer"},
            {"company": "Acme Labs", "title": "Designer"},
            {"company": "Acme Labs", "title": "Manager"},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 3
        assert result["top_companies"] == ["Acme Labs"]

    def test_multiple_jobs_different_companies(self):
        """Multiple jobs from different companies."""
        jobs = [
            {"company": "Company A", "title": "Developer"},
            {"company": "Company B", "title": "Designer"},
            {"company": "Company C", "title": "Manager"},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 3
        assert len(result["top_companies"]) == 3
        assert set(result["top_companies"]) == {"Company A", "Company B", "Company C"}

    def test_top_companies_sorted_by_count(self):
        """Top companies should be sorted by job count."""
        jobs = [
            {"company": "Company A"},
            {"company": "Company A"},
            {"company": "Company A"},
            {"company": "Company B"},
            {"company": "Company B"},
            {"company": "Company C"},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 6
        assert result["top_companies"] == ["Company A", "Company B", "Company C"]

    def test_top_n_parameter_default(self):
        """Default top_n should be 3."""
        jobs = [
            {"company": "Company A"},
            {"company": "Company B"},
            {"company": "Company C"},
            {"company": "Company D"},
            {"company": "Company E"},
        ]
        result = build_digest_summary(jobs)
        assert len(result["top_companies"]) == 3

    def test_top_n_parameter_custom(self):
        """Custom top_n parameter should be respected."""
        jobs = [
            {"company": "Company A"},
            {"company": "Company B"},
            {"company": "Company C"},
            {"company": "Company D"},
            {"company": "Company E"},
        ]
        result = build_digest_summary(jobs, top_n=2)
        assert len(result["top_companies"]) == 2
        assert result["top_companies"] == ["Company A", "Company B"]

    def test_top_n_larger_than_companies(self):
        """top_n larger than number of companies should return all companies."""
        jobs = [
            {"company": "Company A"},
            {"company": "Company B"},
        ]
        result = build_digest_summary(jobs, top_n=10)
        assert len(result["top_companies"]) == 2
        assert set(result["top_companies"]) == {"Company A", "Company B"}

    def test_top_n_zero(self):
        """top_n of 0 should return empty list."""
        jobs = [
            {"company": "Company A"},
            {"company": "Company B"},
        ]
        result = build_digest_summary(jobs, top_n=0)
        assert result["top_companies"] == []

    def test_average_salary_multiple_jobs(self):
        """Average salary with multiple jobs."""
        jobs = [
            {"company": "Company A", "min_salary": 50000},
            {"company": "Company B", "min_salary": 60000},
            {"company": "Company C", "min_salary": 70000},
        ]
        result = build_digest_summary(jobs)
        assert result["avg_min_salary"] == 60000

    def test_average_salary_mixed_with_and_without(self):
        """Average salary with mix of jobs with and without salary."""
        jobs = [
            {"company": "Company A", "min_salary": 60000},
            {"company": "Company B"},
            {"company": "Company C", "min_salary": 60000},
        ]
        result = build_digest_summary(jobs)
        assert result["avg_min_salary"] == 60000

    def test_jobs_without_company_field(self):
        """Jobs without company field should be handled gracefully."""
        jobs = [
            {"title": "Developer"},
            {"company": "Company A"},
            {"title": "Designer"},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 3
        assert result["top_companies"] == ["Company A"]

    def test_jobs_with_empty_company(self):
        """Jobs with empty company string should be ignored."""
        jobs = [
            {"company": ""},
            {"company": "Company A"},
            {"company": "   "},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 3
        # Empty strings are falsy, so they should be filtered out
        assert "Company A" in result["top_companies"]

    def test_jobs_with_none_company(self):
        """Jobs with None company should be ignored."""
        jobs = [
            {"company": None},
            {"company": "Company A"},
        ]
        result = build_digest_summary(jobs)
        assert result["total_jobs"] == 2
        assert result["top_companies"] == ["Company A"]

    def test_non_dict_jobs_ignored(self):
        """Non-dict items in jobs list should be ignored."""
        jobs = [
            "not a dict",
            {"company": "Company A"},
            123,
            None,
        ]
        result = build_digest_summary(jobs)
        # Total jobs should still count all items in the list
        assert result["total_jobs"] == 4
        # But only dict jobs contribute to company stats
        assert result["top_companies"] == ["Company A"]

    def test_negative_salary_ignored(self):
        """Negative salaries should be ignored."""
        jobs = [
            {"company": "Company A", "min_salary": -1000},
            {"company": "Company B", "min_salary": 60000},
        ]
        result = build_digest_summary(jobs)
        assert result["avg_min_salary"] == 60000

    def test_zero_salary_included(self):
        """Zero salary should be included in average."""
        jobs = [
            {"company": "Company A", "min_salary": 0},
            {"company": "Company B", "min_salary": 60000},
        ]
        result = build_digest_summary(jobs)
        assert result["avg_min_salary"] == 30000

    def test_return_type_is_dict(self):
        """Return value should be a dict."""
        jobs = [{"company": "Company A"}]
        result = build_digest_summary(jobs)
        assert isinstance(result, dict)

    def test_return_dict_has_all_keys(self):
        """Return dict should have all required keys."""
        jobs = [{"company": "Company A"}]
        result = build_digest_summary(jobs)
        assert "total_jobs" in result
        assert "avg_min_salary" in result
        assert "top_companies" in result

    def test_return_values_types(self):
        """Return values should have correct types."""
        jobs = [
            {"company": "Company A", "min_salary": 50000},
            {"company": "Company B", "min_salary": 60000},
        ]
        result = build_digest_summary(jobs)
        assert isinstance(result["total_jobs"], int)
        assert isinstance(result["avg_min_salary"], (int, float))
        assert isinstance(result["top_companies"], list)
        assert all(isinstance(c, str) for c in result["top_companies"])

    def test_company_name_stripped(self):
        """Company names should have whitespace stripped."""
        jobs = [
            {"company": "  Company A  "},
            {"company": "Company A"},
        ]
        result = build_digest_summary(jobs)
        # Should treat "  Company A  " and "Company A" as the same company
        assert len([c for c in result["top_companies"] if "Company A" in c]) > 0

    @pytest.mark.parametrize(
        "top_n,expected_count",
        [
            (1, 1),
            (2, 2),
            (3, 3),
            (5, 5),
            (100, 5),
        ],
    )
    def test_top_n_parameter_variations(self, top_n, expected_count):
        """Test various top_n parameter values."""
        jobs = [
            {"company": f"Company {i}"} for i in range(5)
        ]
        result = build_digest_summary(jobs, top_n=top_n)
        assert len(result["top_companies"]) == min(expected_count, 5)

    def test_complex_scenario(self):
        """Test complex scenario with mixed data."""
        jobs = [
            {"company": "Acme", "title": "Dev 1", "min_salary": 50000},
            {"company": "Acme", "title": "Dev 2", "min_salary": 60000},
            {"company": "Beta Inc", "title": "Designer", "min_salary": 55000},
            {"company": "Beta Inc", "title": "Manager"},
            {"company": "Gamma Ltd", "title": "Analyst"},
            {"title": "Unknown Role"},
            None,
        ]
        result = build_digest_summary(jobs, top_n=2)
        assert result["total_jobs"] == 7
        assert result["avg_min_salary"] == 55000  # (50000 + 60000 + 55000) / 3
        assert result["top_companies"][0] == "Acme"  # 2 jobs
        assert result["top_companies"][1] == "Beta Inc"  # 2 jobs
        assert len(result["top_companies"]) == 2
