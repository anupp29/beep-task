"""Module for generating digest summaries from job listings."""
from jobfeed.salary_stats import average_min_salary
from jobfeed.company_stats import top_companies


def build_digest_summary(jobs: list[dict], top_n: int = 3) -> dict:
    """
    Build a digest summary from a list of jobs.

    Args:
        jobs: List of job dictionaries
        top_n: Number of top companies to include in the summary (default: 3)

    Returns:
        Dictionary containing:
            - total_jobs: Total number of jobs
            - avg_min_salary: Average minimum salary across jobs
            - top_companies: List of top companies by job count
    """
    return {
        "total_jobs": len(jobs),
        "avg_min_salary": average_min_salary(jobs),
        "top_companies": top_companies(jobs, limit=top_n),
    }
