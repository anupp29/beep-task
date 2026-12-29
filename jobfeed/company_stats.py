"""Module for company-related statistics from job listings."""
from collections import Counter


def top_companies(jobs: list[dict], limit: int = 3) -> list[str]:
    """
    Get the top companies by number of job postings.

    Args:
        jobs: List of job dictionaries, each potentially containing 'company' field
        limit: Maximum number of companies to return (default: 3)

    Returns:
        List of company names (strings) sorted by job count (descending), up to 'limit' entries.
        Returns empty list if no jobs are provided or no companies found.
    """
    if not jobs:
        return []

    companies = []
    for job in jobs:
        if isinstance(job, dict):
            company = job.get("company")
            if company and isinstance(company, str):
                companies.append(company.strip())

    if not companies:
        return []

    # Count occurrences and get top N
    counter = Counter(companies)
    top = counter.most_common(limit)

    return [company for company, _count in top]
