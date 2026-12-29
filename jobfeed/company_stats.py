"""Company statistics and analysis utilities."""
from collections import Counter
from jobfeed.company_utils import normalize_company
from jobfeed.salary_utils import parse_min_salary  # noqa: F401


def top_companies(jobs: list[dict], limit: int = 3) -> list[tuple[str, int]]:
    """
    Return the top companies by job count.

    Args:
        jobs: List of job dictionaries, each with a 'company' key.
        limit: Maximum number of companies to return (default: 3).

    Returns:
        List of (company_name, count) tuples sorted by count (descending) then name (ascending).
        Returns empty list if limit <= 0.

    Examples:
        >>> top_companies([{"company": "Acme"}, {"company": "Acme"}, {"company": "Globex"}])
        [('Acme', 2), ('Globex', 1)]

        >>> top_companies([{"company": "Acme"}], limit=0)
        []
    """
    if limit <= 0:
        return []

    # Normalize company names and filter out empty ones
    companies = [
        normalize_company(job.get("company"))
        for job in jobs
        if isinstance(job, dict)
    ]
    companies = [c for c in companies if c]  # Filter out empty strings

    if not companies:
        return []

    # Count companies and sort by count (descending) then name (ascending)
    counter = Counter(companies)
    sorted_companies = sorted(counter.items(), key=lambda x: (-x[1], x[0]))

    return sorted_companies[:limit]
