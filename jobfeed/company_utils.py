"""Company-related utility functions."""
import re


def _clean_text(value):
    """Clean and normalize text by collapsing whitespace."""
    if value is None:
        return ""
    return " ".join(str(value).split())


def normalize_company(company):
    """
    Normalize a company name for consistent comparison and display.

    Returns titlecased, stripped company name, or empty string if None/blank.
    """
    c = _clean_text(company)
    if not c:
        return ""
    # Return titlecased version for display, similar to normalize_city
    return re.sub(r"'S\b", "'s", c.title())
