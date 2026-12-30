"""Location matching utility for job preferences."""


def location_score(
    job_city: str | None, preferred_cities: list[str], is_remote: bool = False
) -> float:
    """
    Calculate a location match score for a job.

    Args:
        job_city: The city of the job posting (may be None)
        preferred_cities: List of preferred cities to match against
        is_remote: Whether the job is remote

    Returns:
        1.0 if job_city matches any preferred city (case-insensitive, whitespace-stripped)
        0.8 if job is remote
        0.0 otherwise
    """
    # Check if job_city matches any preferred city
    if job_city is not None:
        normalized_job_city = job_city.strip().lower()
        normalized_preferred = [city.strip().lower() for city in preferred_cities]
        if normalized_job_city in normalized_preferred:
            return 1.0

    # Check if remote
    if is_remote:
        return 0.8

    # No match
    return 0.0
