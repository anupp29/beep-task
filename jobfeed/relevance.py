"""Calculate relevance score for jobs based on skills and recency."""
from jobfeed.skills import extract_skills
from jobfeed.recency import recency_score


def score_relevance(job: dict, wanted_skills: set[str]) -> float:
    """
    Calculate a relevance score for a job based on skill match and recency.

    The score is a weighted combination:
    - 70% skill relevance (ratio of matched skills to wanted skills)
    - 30% recency score (exponential decay based on days_ago)

    Args:
        job: Dictionary containing job data with 'title', 'description', and 'days_ago' keys.
        wanted_skills: Set of skill names to match against.

    Returns:
        A float score between 0.0 and 1.0, rounded to 4 decimal places.
    """
    # Calculate skill ratio
    job_text = f"{job.get('title', '')} {job.get('description', '')}"
    matched_skills = extract_skills(job_text, wanted_skills)
    skill_ratio = (
        len(matched_skills) / len(wanted_skills)
        if wanted_skills
        else 0.0
    )

    # Calculate recency score
    days_ago = job.get('days_ago')
    recency = recency_score(days_ago)

    # Return weighted combination
    return round(0.7 * skill_ratio + 0.3 * recency, 4)
