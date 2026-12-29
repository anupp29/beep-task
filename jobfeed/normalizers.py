"""Utility functions to normalize job posting fields."""


def normalize_city(value: str | None) -> str:
    """
    Normalize a city name by stripping, collapsing whitespace, and applying title case.

    Args:
        value: A city name string or None.

    Returns:
        Empty string if input is None or blank after stripping.
        Otherwise: stripped string with internal whitespace collapsed to single spaces,
        then converted to title case.

    Examples:
        normalize_city(None) -> ""
        normalize_city("") -> ""
        normalize_city("  ") -> ""
        normalize_city("bangalore") -> "Bangalore"
        normalize_city("  new   delhi  ") -> "New Delhi"
        normalize_city("SAN FRANCISCO") -> "San Francisco"
    """
    if value is None:
        return ""

    # Strip leading/trailing whitespace
    stripped = value.strip()

    # Return empty string if nothing left after stripping
    if not stripped:
        return ""

    # Collapse internal whitespace to single spaces
    normalized = " ".join(stripped.split())

    # Apply title case
    return normalized.title()
