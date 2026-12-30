"""Tests for jobfeed.ranker.rank_jobs function."""
import pytest
from jobfeed.ranker import rank_jobs


class TestRankJobsBasic:
    """Test basic functionality of rank_jobs."""

    def test_returns_empty_list_when_limit_zero(self):
        """Should return empty list when limit is 0."""
        jobs = [
            {
                'title': 'Python Dev',
                'description': 'Python required',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
        ]
        wanted_skills = {'python'}
        preferred_cities = ['Bangalore']
        result = rank_jobs(jobs, wanted_skills, preferred_cities, limit=0)
        assert result == []

    def test_returns_empty_list_when_limit_negative(self):
        """Should return empty list when limit is negative."""
        jobs = [{'title': 'Python Dev', 'description': 'Python', 'days_ago': 0}]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=-1)
        assert result == []

    def test_returns_single_job_when_one_provided(self):
        """Should return single job in list when one job provided."""
        job = {
            'title': 'Python Dev',
            'description': 'Python required',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert len(result) == 1
        assert 'score' in result[0]

    def test_adds_score_field_to_jobs(self):
        """Should add score field to each returned job."""
        jobs = [
            {
                'title': 'Python Dev',
                'description': 'Python required',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=1)
        assert 'score' in result[0]
        assert isinstance(result[0]['score'], float)

    def test_respects_limit_parameter(self):
        """Should return at most limit jobs."""
        jobs = [
            {
                'title': f'Job {i}',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
            for i in range(10)
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=3)
        assert len(result) == 3

    def test_returns_fewer_jobs_if_fewer_than_limit_available(self):
        """Should return fewer jobs if input has fewer than limit."""
        jobs = [
            {
                'title': f'Job {i}',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
            for i in range(3)
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=10)
        assert len(result) == 3


class TestRankJobsScoring:
    """Test score calculation in rank_jobs."""

    def test_score_combines_relevance_and_location(self):
        """Should combine scores: 75% relevance + 25% location."""
        job = {
            'title': 'Python Dev',
            'description': 'Python required',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        # score_relevance with perfect match and recent = 1.0
        # location_score with city match = 1.0
        # expected: 0.75 * 1.0 + 0.25 * 1.0 = 1.0
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert result[0]['score'] == 1.0

    def test_score_with_location_mismatch(self):
        """Should reduce score when location doesn't match."""
        job = {
            'title': 'Python Dev',
            'description': 'Python required',
            'days_ago': 0,
            'city': 'Mumbai',
            'is_remote': False
        }
        # score_relevance with perfect match and recent = 1.0
        # location_score with no match = 0.0
        # expected: 0.75 * 1.0 + 0.25 * 0.0 = 0.75
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert result[0]['score'] == 0.75

    def test_score_with_remote_job(self):
        """Should give 0.8 score for remote jobs."""
        job = {
            'title': 'Python Dev',
            'description': 'Python required',
            'days_ago': 0,
            'city': 'Mumbai',
            'is_remote': True
        }
        # score_relevance with perfect match and recent = 1.0
        # location_score for remote = 0.8
        # expected: 0.75 * 1.0 + 0.25 * 0.8 = 0.95
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert result[0]['score'] == 0.95

    def test_score_rounded_to_four_decimals(self):
        """Should round score to 4 decimal places."""
        job = {
            'title': 'Python Dev',
            'description': 'Python and JavaScript',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        # score_relevance with 2/3 skills match = 0.6667, recency 1.0
        # 0.7 * 0.6667 + 0.3 * 1.0 = 0.7667
        # location_score = 1.0
        # expected: 0.75 * 0.7667 + 0.25 * 1.0 = 0.575 + 0.25 = 0.825
        result = rank_jobs([job], {'python', 'javascript', 'java'}, ['Bangalore'], limit=1)
        # Check it has at most 4 decimal places
        assert len(str(result[0]['score']).split('.')[-1]) <= 4


class TestRankJobsSorting:
    """Test sorting of ranked jobs."""

    def test_sorts_by_score_descending(self):
        """Should sort jobs by score in descending order."""
        jobs = [
            {
                'title': 'Low Score Job',
                'description': 'C++',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            },
            {
                'title': 'High Score Job',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=2)
        assert result[0]['score'] >= result[1]['score']

    def test_sorts_by_title_ascending_when_scores_equal(self):
        """Should sort by title (ascending) when scores are equal."""
        jobs = [
            {
                'title': 'Zebra Job',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Mumbai',
                'is_remote': False
            },
            {
                'title': 'Apple Job',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Mumbai',
                'is_remote': False
            }
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=2)
        # Both have same score, should be ordered by title
        assert result[0]['title'] == 'Apple Job'
        assert result[1]['title'] == 'Zebra Job'

    def test_sorts_by_title_case_insensitive(self):
        """Should sort titles case-insensitively."""
        jobs = [
            {
                'title': 'ZEBRA Job',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Mumbai',
                'is_remote': False
            },
            {
                'title': 'apple Job',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Mumbai',
                'is_remote': False
            }
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=2)
        assert result[0]['title'] == 'apple Job'
        assert result[1]['title'] == 'ZEBRA Job'


class TestRankJobsMutation:
    """Test that rank_jobs does not mutate input."""

    def test_does_not_mutate_original_jobs(self):
        """Should not mutate the original jobs list."""
        original_job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        jobs = [original_job]
        rank_jobs(jobs, {'python'}, ['Bangalore'], limit=1)
        # Check original job was not modified
        assert 'score' not in original_job

    def test_shallow_copy_preserves_original_dict_references(self):
        """Should use shallow copies, so nested objects are not deep-copied."""
        job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False,
            'metadata': {'key': 'value'}
        }
        jobs = [job]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=1)
        # Shallow copy means nested dict is same reference
        assert result[0]['metadata'] is job['metadata']


class TestRankJobsEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_handles_empty_jobs_list(self):
        """Should return empty list when no jobs provided."""
        result = rank_jobs([], {'python'}, ['Bangalore'], limit=5)
        assert result == []

    def test_handles_missing_title_field(self):
        """Should handle jobs with missing title field."""
        job = {
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert len(result) == 1
        # Should use empty string as title for sorting

    def test_handles_missing_city_field(self):
        """Should handle jobs with missing city field."""
        job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'is_remote': False
        }
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert len(result) == 1

    def test_handles_missing_is_remote_field(self):
        """Should handle jobs with missing is_remote field."""
        job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore'
        }
        result = rank_jobs([job], {'python'}, ['Bangalore'], limit=1)
        assert len(result) == 1

    def test_handles_empty_wanted_skills(self):
        """Should handle empty wanted_skills set."""
        job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        result = rank_jobs([job], set(), ['Bangalore'], limit=1)
        assert len(result) == 1

    def test_handles_empty_preferred_cities(self):
        """Should handle empty preferred_cities list."""
        job = {
            'title': 'Python Dev',
            'description': 'Python',
            'days_ago': 0,
            'city': 'Bangalore',
            'is_remote': False
        }
        result = rank_jobs([job], {'python'}, [], limit=1)
        assert len(result) == 1


class TestRankJobsComplex:
    """Test complex scenarios."""

    def test_ranks_multiple_jobs_correctly(self):
        """Should correctly rank multiple jobs by combined score."""
        jobs = [
            {
                'title': 'Remote Python Dev',
                'description': 'Python required',
                'days_ago': 0,
                'city': 'Mumbai',
                'is_remote': True
            },
            {
                'title': 'Local Python Dev',
                'description': 'Python required',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            },
            {
                'title': 'C++ Dev',
                'description': 'C++',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
        ]
        result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=3)
        # Local match should be highest
        assert result[0]['title'] == 'Local Python Dev'
        # Remote should be second
        assert result[1]['title'] == 'Remote Python Dev'

    def test_returns_correct_number_of_jobs(self):
        """Should return exactly the number specified by limit."""
        jobs = [
            {
                'title': f'Job {i}',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            }
            for i in range(100)
        ]
        for limit in [1, 5, 10, 50, 100, 200]:
            result = rank_jobs(jobs, {'python'}, ['Bangalore'], limit=limit)
            assert len(result) == min(limit, 100)

    def test_scores_are_between_0_and_1(self):
        """All scores should be between 0 and 1."""
        jobs = [
            {
                'title': 'Python Dev',
                'description': 'Python',
                'days_ago': 0,
                'city': 'Bangalore',
                'is_remote': False
            },
            {
                'title': 'C++ Dev',
                'description': 'C++',
                'days_ago': 100,
                'city': 'Mumbai',
                'is_remote': False
            },
            {
                'title': 'Java Dev',
                'description': 'Java',
                'days_ago': 0,
                'city': None,
                'is_remote': True
            }
        ]
        result = rank_jobs(jobs, {'python', 'java'}, ['Bangalore'], limit=3)
        for job in result:
            assert 0.0 <= job['score'] <= 1.0
