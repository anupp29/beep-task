from typing import List, Dict

import pytest
from jobfeed.filters import filter_by_companies


def test_filter_by_companies_empty_companies():
    jobs = [{"id": 1, "company": "Tech Corp"}]
    assert filter_by_companies(jobs, []) == []


def test_filter_by_companies_whitespace_companies():
    jobs = [{"id": 1, "company": "Tech Corp"}]
    assert filter_by_companies(jobs, [" ", "  "]) == []


def test_filter_by_companies_valid_match():
    jobs = [
        {"id": 1, "company": "Tech Corp"},
        {"id": 2, "company": "Startup Inc"},
        {"id": 3, "company": "Consulting Ltd"}
    ]
    companies = ["tech corp", "consulting"]
    result = filter_by_companies(jobs, companies)
    assert len(result) == 2
    assert result[0]["id"] == 1
    assert result[1]["id"] == 3


def test_filter_by_companies_case_insensitive():
    jobs = [{"id": 1, "company": "Tech Corp"}]
    companies = ["TECH CORP"]
    assert filter_by_companies(jobs, companies) == [jobs[0]]


def test_filter_by_companies_ignores_invalid_company():
    jobs = [
        {"id": 1, "company": "Tech Corp"},
        {"id": 2, "company": 42},
        {"id": 3, "company": None},
        {"id": 4, "company": ""}
    ]
    companies = ["tech corp"]
    result = filter_by,companies(jobs, companies)
    assert len(result) == 1
    assert result[0]["id"] == 1


def test_filter_by_companies_preserves_order():
    jobs = [
        {"id": 3, "company": "Tech Corp"},
        {"id": 1, "company": "Tech Corp"},
        {"id": 2, "company": "Startup Inc"}
    ]
    companies = ["tech corp"]
    result = filter_by_companies(jobs, companies)
    assert [job["id"] for job in result] == [3, 1]
