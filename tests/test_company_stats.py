"""Unit tests for jobfeed.company_stats module."""
import pytest
from jobfeed.company_stats import top_companies


class TestTopCompaniesBasic:
    """Basic functionality tests for top_companies."""

    def test_empty_jobs_list(self):
        """Empty input returns empty result."""
        assert top_companies([]) == []

    def test_single_job(self):
        """Single job returns single company with count 1."""
        result = top_companies([{"company": "Acme"}])
        assert result == [("Acme", 1)]

    def test_multiple_jobs_same_company(self):
        """Multiple jobs from same company count correctly."""
        result = top_companies(
            [{"company": "Acme"}, {"company": "Acme"}, {"company": "Acme"}]
        )
        assert result == [("Acme", 3)]

    def test_multiple_jobs_different_companies(self):
        """Multiple jobs from different companies sorted by count then name."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "Acme"},
                {"company": "Globex"},
                {"company": "Initech"},
            ]
        )
        assert result == [("Acme", 2), ("Globex", 1), ("Initech", 1)]

    def test_default_limit_three(self):
        """Default limit is 3."""
        result = top_companies(
            [
                {"company": f"Company{i}"}
                for i in range(5)
            ]
        )
        assert len(result) == 3

    def test_custom_limit(self):
        """Custom limit is respected."""
        result = top_companies(
            [
                {"company": f"Company{i}"}
                for i in range(5)
            ],
            limit=2,
        )
        assert len(result) == 2

    def test_limit_larger_than_unique_companies(self):
        """Limit larger than unique companies returns all companies."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "Globex"},
            ],
            limit=10,
        )
        assert len(result) == 2


class TestTopCompaniesSorting:
    """Sorting behavior tests."""

    def test_sorted_by_count_descending(self):
        """Companies sorted by count in descending order."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "Acme"},
                {"company": "Acme"},
                {"company": "Globex"},
                {"company": "Globex"},
                {"company": "Initech"},
            ]
        )
        counts = [count for _, count in result]
        assert counts == sorted(counts, reverse=True)

    def test_sorted_by_name_when_counts_equal(self):
        """When counts are equal, sort alphabetically by name."""
        result = top_companies(
            [
                {"company": "Zebra"},
                {"company": "Apple"},
                {"company": "Banana"},
            ]
        )
        # All have count 1, should be sorted alphabetically
        assert result == [("Apple", 1), ("Banana", 1), ("Zebra", 1)]

    def test_mixed_counts_and_alphabetic_sort(self):
        """Sort by count first, then alphabetically."""
        result = top_companies(
            [
                {"company": "Zebra"},
                {"company": "Zebra"},
                {"company": "Apple"},
                {"company": "Apple"},
                {"company": "Banana"},
            ]
        )
        # Zebra(2), Apple(2), Banana(1)
        # Zebra and Apple both have count 2, so alphabetically Apple then Zebra
        assert result == [("Apple", 2), ("Zebra", 2), ("Banana", 1)]


class TestTopCompaniesCaseInsensitivity:
    """Case insensitivity tests."""

    def test_case_insensitive_matching(self):
        """Companies with different cases are counted together."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "ACME"},
                {"company": "acme"},
            ]
        )
        # All variations should be normalized to "Acme"
        assert result == [("Acme", 3)]

    def test_case_insensitive_with_apostrophes(self):
        """Company names with apostrophes handled correctly."""
        result = top_companies(
            [
                {"company": "McDonald's"},
                {"company": "mcdonald's"},
            ]
        )
        # Both should normalize to "Mcdonald'S" (title case with apostrophe handling)
        assert len(result) == 1
        assert result[0][1] == 2

    def test_whitespace_normalization(self):
        """Extra whitespace normalized."""
        result = top_companies(
            [
                {"company": "Acme Corp"},
                {"company": "  Acme   Corp  "},
            ]
        )
        assert result == [("Acme Corp", 2)]


class TestTopCompaniesBoundaryConditions:
    """Boundary condition tests."""

    def test_limit_zero_returns_empty(self):
        """Limit of 0 returns empty list."""
        result = top_companies([{"company": "Acme"}], limit=0)
        assert result == []

    def test_limit_negative_returns_empty(self):
        """Negative limit returns empty list."""
        result = top_companies([{"company": "Acme"}], limit=-1)
        assert result == []

    def test_limit_one(self):
        """Limit of 1 returns only top company."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "Acme"},
                {"company": "Globex"},
            ],
            limit=1,
        )
        assert result == [("Acme", 2)]

    def test_none_company_field_ignored(self):
        """Jobs without company field are ignored."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"title": "No company field"},
            ]
        )
        assert result == [("Acme", 1)]

    def test_empty_string_company_filtered(self):
        """Empty company names are filtered out."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": ""},
            ]
        )
        assert result == [("Acme", 1)]

    def test_whitespace_only_company_filtered(self):
        """Whitespace-only company names are filtered out."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": "   "},
                {"company": "\t"},
            ]
        )
        assert result == [("Acme", 1)]

    def test_none_company_field_treated_as_missing(self):
        """None company field is treated as missing."""
        result = top_companies(
            [
                {"company": "Acme"},
                {"company": None},
            ]
        )
        assert result == [("Acme", 1)]


class TestTopCompaniesTypeHandling:
    """Type handling and edge cases."""

    def test_non_dict_items_ignored(self):
        """Non-dict items in jobs list are ignored."""
        result = top_companies(
            [
                {"company": "Acme"},
                "not a dict",
                None,
                {"company": "Globex"},
            ]
        )
        assert len(result) == 2
        assert ("Acme", 1) in result
        assert ("Globex", 1) in result

    def test_mixed_valid_and_invalid_entries(self):
        """Mix of valid and invalid entries handled correctly."""
        result = top_companies(
            [
                {"company": "Acme", "title": "Engineer"},
                {"title": "No company"},
                {"company": "Acme"},
                123,
                [],
                {"company": "Globex"},
            ]
        )
        assert len(result) == 2


class TestTopCompaniesExamples:
    """Real-world-like examples."""

    def test_tech_companies_example(self):
        """Example with tech companies."""
        jobs = [
            {"company": "Google", "title": "Engineer"},
            {"company": "Google", "title": "Manager"},
            {"company": "Facebook", "title": "Engineer"},
            {"company": "Amazon", "title": "Engineer"},
            {"company": "Amazon", "title": "Manager"},
            {"company": "Amazon", "title": "Lead"},
        ]
        result = top_companies(jobs, limit=3)
        assert result == [("Amazon", 3), ("Google", 2), ("Facebook", 1)]

    def test_duplicate_companies_normalized(self):
        """Duplicate companies with variations are normalized."""
        jobs = [
            {"company": "INFOSYS"},
            {"company": "Infosys"},
            {"company": "infosys"},
            {"company": "TCS"},
            {"company": "tcs"},
        ]
        result = top_companies(jobs)
        assert len(result) == 2
        infosys_entry = [r for r in result if r[0].lower() == "infosys"][0]
        assert infosys_entry[1] == 3
