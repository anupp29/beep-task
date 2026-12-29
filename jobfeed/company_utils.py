"""Company normalization utilities."""


def _clean_text(value):
    """Clean and normalize text: strip whitespace, collapse multiple spaces."""
    if value is None:
        return ""
    return " ".join(str(value).split())


def normalize_company(company):
    """
    Normalize a company name by cleaning whitespace.

    Returns empty string for None or whitespace-only input.
    Returns cleaned company name otherwise.
    """
    return _clean_text(company)
