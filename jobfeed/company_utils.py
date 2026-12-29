"""Utilities for normalizing company data."""
import string


def normalize_company(name: str | None) -> str:
    """Normalize a company name.

    Returns empty string for None or blank input.
    Otherwise: strips leading/trailing whitespace, collapses internal
    whitespace to single spaces, and removes trailing '.' or ','.

    Args:
        name: Company name or None.

    Returns:
        Normalized company name, or empty string.

    Examples:
        >>> normalize_company(None)
        ''
        >>> normalize_company('  Acme  Corp  ')
        'Acme Corp'
        >>> normalize_company('Tech Labs,')
        'Tech Labs'
        >>> normalize_company('Big  Co.')
        'Big Co'
    """
    if name is None:
        return ""

    # Convert to string and strip leading/trailing whitespace
    text = str(name).strip()

    # Return empty string if blank after stripping
    if not text:
        return ""

    # Collapse internal whitespace to single spaces
    text = " ".join(text.split())

    # Strip trailing '.' or ',' and any whitespace that may precede them
    text = text.rstrip(".,").rstrip()

    # Return empty string if nothing meaningful remains
    if not text:
        return ""

    # Return empty string if only punctuation remains
    if all(c in string.punctuation for c in text):
        return ""

    return text
