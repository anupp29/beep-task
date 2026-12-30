"""Rank jobs based on relevance and location match."""
from copy import copy
from jobfeed.relevance import score_relevance
from jobfeed.location_match import location_score


def rank_jobs(
    jobs: list[dict],
    wanted_skills: set[str],
    preferred_cities: list[str],
    limit: int = 5,
) -> list[dict]:
    """
    Rank jobs based on relevance and location, then return the top `limit` jobs.

    Combines skill relevance (75%) and location match (25%) to produce a
    final score for each job. Returns the top-ranked jobs sorted by score
    (descending) and title (ascending).

    Args:
        jobs: List of job dictionaries containing job data.
        wanted_skills: Set of skill names to match against.
        preferred_cities: List of preferred cities.
        limit: Maximum number of jobs to return (default 5).

    Returns:
        List of ranked job dictionaries with added 'score' field,
        sorted by score (descending) and title (ascending).
        Returns empty list if limit <= 0. Original jobs are not mutated.
    """
    if limit <= 0:
        return []

    # Create shallow copies with scores
    ranked_jobs = []
    for job in jobs:
        job_copy = copy(job)
        relevance_score_val = score_relevance(job, wanted_skills)
        location_score_val = location_score(
            job.get('city'),
            preferred_cities,
            bool(job.get('is_remote'))
        )
        combined_score = round(
            0.75 * relevance_score_val + 0.25 * location_score_val,
            4
        )
        job_copy['score'] = combined_score
        ranked_jobs.append(job_copy)

    # Sort by (-score, title)
    ranked_jobs.sort(
        key=lambda j: (-j['score'], str(j.get('title', '')).lower())
    )

    # Return top limit
    return ranked_jobs[:limit]
