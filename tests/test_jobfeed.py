import pytest
from jobfeed.feed import format_salary


def test_format_salary_not_disclosed():
    assert format_salary(None, None) == "Not disclosed"

def test_format_salary_min_only():
    assert format_salary(5, None) == "5 LPA"

def test_format_salary_max_only():
    assert format_salary(None, 10) == "Up to 10 LPA"

def test_format_salary_both():
    assert format_salary(3, 6) == "3-6 LPA"