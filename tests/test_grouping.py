import pytest
from jobfeed.grouping import count_jobs_by_city


def test_count_jobs_by_city_empty_list():
    assert count_jobs_by_city([]) == {}


def test_count_jobs_by_city_valid_cities():
    jobs = [{'city': 'New York'}, {'city': 'new york'}, {'city': 'NEW YORK'}]
    expected = {'new york': 3}
    assert count_jobs_by_city(jobs) == expected


def test_count_jobs_by_city_invalid_cities():
    jobs = [
        {'city': 123},  # not a string
        {'city': '  '},  # blank after stripping
        {'city': None},  # None
        {'city': 'San Francisco'},  # valid
    ]
    expected = {'san francisco': 1}
    assert count_jobs_by_city(jobs) == expected


def test_count_jobs_by_city_mixed():
    jobs = [
        {'city': 'Los Angeles'},
        {'city': 'los angeles'},
        {'city': '  '},
        {'city': None},
        {'city': 'Chicago'},
    ]
    expected = {'los angeles': 2, 'chicago': 1}
    assert count_jobs_by_city(jobs) == expected