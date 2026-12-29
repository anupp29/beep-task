"""Validators for job data."""


def is_valid_job(job: dict) -> bool:
    """Check if a job is valid.

    A job is valid if it is a dict with a non-empty stripped string title and company.

    Args:
        job: The job object to validate.

    Returns:
        True if the job has non-empty stripped string title and company, False otherwise.
    """
    if not isinstance(job, dict):
        return False

    title = job.get("title")
    company = job.get("company")

    # Check if both title and company are strings
    if not isinstance(title, str) or not isinstance(company, str):
        return False

    # Check if both title and company have non-empty stripped values
    return bool(title.strip()) and bool(company.strip())
