"""Validation helpers for job feed entries."""


def is_valid_job(job: dict) -> bool:
    """
    Check if a job entry is valid.

    A job is valid if it is a dict with non-empty stripped string title and company.

    Args:
        job: The job entry to validate (should be a dict).

    Returns:
        True if the job has non-empty stripped string title and company, False otherwise.
    """
    if not isinstance(job, dict):
        return False

    title = job.get("title")
    company = job.get("company")

    # Check if title is a string and has non-empty content when stripped
    if not isinstance(title, str) or not title.strip():
        return False

    # Check if company is a string and has non-empty content when stripped
    if not isinstance(company, str) or not company.strip():
        return False

    return True
