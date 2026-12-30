"""Tests for jobfeed.relevance.score_relevance function."""
import pytest
from jobfeed.relevance import score_relevance


class TestScoreRelevanceBasic:
    """Test basic functionality of score_relevance."""

    def test_perfect_skill_match_recent_job(self):
        """Should return high score when all skills match and job is recent."""
        job = {
            'title': 'Python Developer',
            'description': 'Looking for Python and JavaScript skills',
            'days_ago': 0
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 2/2 = 1.0, recency = 1.0
        # 0.7 * 1.0 + 0.3 * 1.0 = 1.0
        assert score == 1.0

    def test_partial_skill_match_recent_job(self):
        """Should return moderate score when only some skills match."""
        job = {
            'title': 'Python Developer',
            'description': 'Work with Python',
            'days_ago': 0
        }
        wanted_skills = {'python', 'javascript', 'java'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/3, recency = 1.0
        # 0.7 * (1/3) + 0.3 * 1.0 = 0.2333 + 0.3 = 0.5333
        assert score == 0.5333

    def test_no_skill_match_recent_job(self):
        """Should return moderate score when no skills match but job is recent."""
        job = {
            'title': 'C++ Developer',
            'description': 'Work with C++ and Rust',
            'days_ago': 0
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 0/2 = 0.0, recency = 1.0
        # 0.7 * 0.0 + 0.3 * 1.0 = 0.3
        assert score == 0.3

    def test_perfect_skill_match_old_job(self):
        """Should return moderate score when skills match but job is old."""
        job = {
            'title': 'Python Developer',
            'description': 'Python and JavaScript required',
            'days_ago': 100
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 2/2 = 1.0, recency = 0.5^(100/14) ≈ 0.0069
        # 0.7 * 1.0 + 0.3 * 0.0069 ≈ 0.7021
        assert score == 0.7021


class TestScoreRelevanceEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_wanted_skills(self):
        """Should return 0.0 when wanted_skills is empty."""
        job = {
            'title': 'Python Developer',
            'description': 'Python and JavaScript',
            'days_ago': 0
        }
        wanted_skills = set()
        score = score_relevance(job, wanted_skills)
        assert score == 0.3  # skill_ratio = 0.0, recency = 1.0

    def test_missing_job_fields(self):
        """Should handle jobs with missing title or description fields."""
        job = {
            'days_ago': 0
        }
        wanted_skills = {'python'}
        score = score_relevance(job, wanted_skills)
        # Empty text, no skills matched
        # skill_ratio = 0/1 = 0.0, recency = 1.0
        # 0.7 * 0.0 + 0.3 * 1.0 = 0.3
        assert score == 0.3

    def test_missing_days_ago_field(self):
        """Should handle jobs with missing days_ago field."""
        job = {
            'title': 'Python Developer',
            'description': 'Python required'
        }
        wanted_skills = {'python'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/1 = 1.0, recency = 0.0 (None)
        # 0.7 * 1.0 + 0.3 * 0.0 = 0.7
        assert score == 0.7

    def test_empty_job_dict(self):
        """Should handle completely empty job dictionary."""
        job = {}
        wanted_skills = {'python'}
        score = score_relevance(job, wanted_skills)
        # Empty text, no skills matched, recency = 0.0
        # skill_ratio = 0/1 = 0.0, recency = 0.0
        # 0.7 * 0.0 + 0.3 * 0.0 = 0.0
        assert score == 0.0

    def test_single_wanted_skill_match(self):
        """Should correctly calculate ratio with single wanted skill."""
        job = {
            'title': 'Python Expert',
            'description': 'Master Python',
            'days_ago': 0
        }
        wanted_skills = {'python'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/1 = 1.0, recency = 1.0
        assert score == 1.0

    def test_case_insensitive_skill_matching(self):
        """Should match skills case-insensitively."""
        job = {
            'title': 'PYTHON Developer',
            'description': 'Work with PyThOn',
            'days_ago': 0
        }
        wanted_skills = {'python'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/1 = 1.0, recency = 1.0
        assert score == 1.0


class TestScoreRelevanceRecencyIntegration:
    """Test recency integration with relevance scoring."""

    def test_recent_job_high_recency_score(self):
        """Should give high recency contribution for recent jobs."""
        job = {
            'title': 'Job',
            'description': 'Job',
            'days_ago': 0
        }
        wanted_skills = set()
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 0.0, recency = 1.0
        # 0.7 * 0.0 + 0.3 * 1.0 = 0.3
        assert score == 0.3

    def test_one_day_old_job(self):
        """Should handle jobs one day old."""
        job = {
            'title': 'Job',
            'description': 'Job',
            'days_ago': 1
        }
        wanted_skills = set()
        score = score_relevance(job, wanted_skills)
        # recency_score(1) = 0.9517
        # 0.7 * 0.0 + 0.3 * 0.9517 = 0.2855
        assert score == 0.2855

    def test_at_half_life_days(self):
        """Should correctly score job at half-life (14 days)."""
        job = {
            'title': 'Job',
            'description': 'Job',
            'days_ago': 14
        }
        wanted_skills = set()
        score = score_relevance(job, wanted_skills)
        # recency_score(14) = 0.5
        # 0.7 * 0.0 + 0.3 * 0.5 = 0.15
        assert score == 0.15


class TestScoreRelevanceWeighting:
    """Test the weighting between skills and recency."""

    def test_weighting_70_skills_30_recency(self):
        """Should correctly apply 70/30 weight split."""
        job = {
            'title': 'Python',
            'description': 'JavaScript',
            'days_ago': 14
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 2/2 = 1.0, recency = 0.5
        # 0.7 * 1.0 + 0.3 * 0.5 = 0.85
        assert score == 0.85

    def test_half_skills_half_recency(self):
        """Test scoring with 50/50 skill and recency values."""
        job = {
            'title': 'Python',
            'description': '',
            'days_ago': 14
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/2 = 0.5, recency = 0.5
        # 0.7 * 0.5 + 0.3 * 0.5 = 0.35 + 0.15 = 0.5
        assert score == 0.5


class TestScoreRelevanceRounding:
    """Test that scores are properly rounded to 4 decimals."""

    def test_rounding_to_four_decimals(self):
        """Should round score to exactly 4 decimal places."""
        job = {
            'title': 'Python',
            'description': '',
            'days_ago': 1
        }
        wanted_skills = {'python', 'javascript'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 1/2 = 0.5, recency = 0.9517
        # 0.7 * 0.5 + 0.3 * 0.9517 = 0.35 + 0.28551 = 0.63551 → 0.6355
        assert score == 0.6355
        # Verify it's a proper float with at most 4 decimals
        assert len(str(score).split('.')[-1]) <= 4

    def test_various_rounding_scenarios(self):
        """Test various scenarios that require rounding."""
        # Test case 1: Both components contribute to decimals
        job1 = {'title': 'Python', 'description': '', 'days_ago': 7}
        wanted_skills1 = {'python', 'javascript', 'java'}
        score1 = score_relevance(job1, wanted_skills1)
        # skill_ratio = 1/3 ≈ 0.3333, recency = 0.7071
        # 0.7 * 0.3333 + 0.3 * 0.7071 ≈ 0.2333 + 0.2121 = 0.4455
        assert score1 == 0.4455

        # Test case 2: Rounding down
        job2 = {'title': 'Python', 'description': '', 'days_ago': 28}
        wanted_skills2 = {'python', 'javascript'}
        score2 = score_relevance(job2, wanted_skills2)
        # skill_ratio = 1/2 = 0.5, recency = 0.25
        # 0.7 * 0.5 + 0.3 * 0.25 = 0.35 + 0.075 = 0.425
        assert score2 == 0.425


class TestScoreRelevanceComplex:
    """Test complex scenarios and realistic job data."""

    def test_realistic_job_scenario(self):
        """Test with realistic job data."""
        job = {
            'title': 'Senior Python Developer',
            'description': (
                'We are looking for a Senior Python Developer with '
                'experience in JavaScript and Docker. Skills required: '
                'Python, JavaScript, Docker, AWS, SQL'
            ),
            'days_ago': 3
        }
        wanted_skills = {'python', 'javascript', 'java', 'docker', 'kubernetes'}
        score = score_relevance(job, wanted_skills)
        # Matched skills: python, javascript, docker (3 out of 5)
        # skill_ratio = 3/5 = 0.6
        # recency_score(3) with half_life 14 = 0.5^(3/14) ≈ 0.8537
        # 0.7 * 0.6 + 0.3 * 0.8537 ≈ 0.42 + 0.2561 = 0.6761
        assert 0.675 < score <= 0.68

    def test_no_matching_skills_various_recency(self):
        """Test jobs with no matching skills at different recency levels."""
        wanted_skills = {'python', 'javascript'}

        # Very recent
        job_recent = {'title': 'C++ Dev', 'description': 'Rust', 'days_ago': 0}
        score_recent = score_relevance(job_recent, wanted_skills)
        assert score_recent == 0.3  # 0.7 * 0 + 0.3 * 1.0

        # Very old
        job_old = {'title': 'C++ Dev', 'description': 'Rust', 'days_ago': 100}
        score_old = score_relevance(job_old, wanted_skills)
        # 0.5^(100/14) ≈ 0.0069, so 0.7 * 0 + 0.3 * 0.0069 ≈ 0.0021
        assert score_old == 0.0021

    def test_all_skills_matched(self):
        """Test when all wanted skills are found in job."""
        job = {
            'title': 'All Skills Required',
            'description': (
                'Must have: Python, JavaScript, Docker, Kubernetes, AWS, SQL'
            ),
            'days_ago': 7
        }
        wanted_skills = {'python', 'javascript', 'docker', 'kubernetes', 'aws', 'sql'}
        score = score_relevance(job, wanted_skills)
        # skill_ratio = 6/6 = 1.0
        # recency_score(7) = 0.5^(7/14) ≈ 0.7071
        # 0.7 * 1.0 + 0.3 * 0.7071 ≈ 0.9121
        assert 0.91 < score <= 0.913
