from jobfeed.stats import summarize_jobs
import pytest

def test_summarize_jobs_empty_list():
    result = summarize_jobs([])
    assert result == {
        'total_raw': 0,
        'total_unique': 0,
        'total_fresher': 0,
        'by_city': {}
    }


def test_summarize_jobs_duplicates_and_aliases():
    jobs = [
        {'city': 'bangalore'},
        {'city': 'Bengaluru'},
        {'city': 'bangalore'},
        {'city': 'BENGALURU'}
    ]
    result = summarize_jobs(jobs)
    assert result == {
        'total_raw': 4,
        'total_unique': 1,
        'total_fresher': 0,
        'by_city': {'Bengaluru': 1}
    }


def test_summarize_jobs_fresher_and_non_fresher():
    jobs = [
        {'city': 'New York', 'date': '2023-12-25'},
        {'city': 'Los Angeles', 'date': '2023-12-20'},
        {'city': 'New York', 'date': '2023-12-20'},
    ]
    result = summarize_jobs(jobs)
    assert result == {
        'total_raw': 3,
        'total_unique': 2,
        'total_fresher': 0,
        'by_city': {'Los Angeles': 1, 'New York': 1}
    }

