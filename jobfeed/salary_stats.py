"""Module for salary-related statistics from job listings."""


def average_min_salary(jobs: list[dict]) -> float:
    """
    Calculate the average minimum salary from a list of jobs.

    If jobs contain a 'min_salary' field, calculate the average.
    Returns 0 if no jobs are provided or no salary data is available.

    Args:
        jobs: List of job dictionaries, each potentially containing 'min_salary'

    Returns:
        Average of minimum salaries as a float, or 0 if no salary data available
    """
    if not jobs:
        return 0

    salaries = []
    for job in jobs:
        if isinstance(job, dict) and "min_salary" in job:
            salary = job.get("min_salary")
            if isinstance(salary, (int, float)) and salary >= 0:
                salaries.append(salary)

    if not salaries:
        return 0

    return sum(salaries) / len(salaries)
