"""Job salary statistics."""
from jobfeed.salary_utils import parse_min_salary
from jobfeed.company_utils import normalize_company


def average_min_salary(jobs):
    """
    Calculate average minimum salary from a list of jobs.

    Collects non-None parse_min_salary values for jobs with non-empty
    normalize_company. Returns round(sum/len) or None if the resulting list is empty.

    Args:
        jobs: list[dict] - List of job dictionaries

    Returns:
        int | None - Rounded average minimum salary, or None if no valid jobs
    """
    if not isinstance(jobs, list):
        return None

    salaries = []
    for job in jobs:
        if not isinstance(job, dict):
            continue

        # Check if company is non-empty after normalization
        company = normalize_company(job.get('company'))
        if not company:
            continue

        # Try to parse salary
        salary = parse_min_salary(job.get('salary'))
        if salary is not None:
            salaries.append(salary)

    if not salaries:
        return None

    return round(sum(salaries) / len(salaries))
