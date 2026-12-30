def recency_score(days_ago: int | None, half_life: int = 14) -> float:
    """
    Calculate a recency score using exponential decay.

    Args:
        days_ago: Number of days since the event (None or non-negative integer).
        half_life: Half-life period in days for the decay (default 14). Must be positive.

    Returns:
        A float score between 0.0 and 1.0:
        - 0.0 if days_ago is None or half_life <= 0
        - 1.0 if days_ago <= 0 (recent or today)
        - 0.5 ** (days_ago / half_life) rounded to 4 decimals otherwise
    """
    if days_ago is None or half_life <= 0:
        return 0.0
    if days_ago <= 0:
        return 1.0
    return round(0.5 ** (days_ago / half_life), 4)
