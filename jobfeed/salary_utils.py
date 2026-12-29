"""Utility functions for parsing and handling salary information."""
import re


def parse_min_salary(salary: str | None) -> int | None:
    """
    Parse the minimum salary from a salary string.

    Strips commas and returns the first integer found via regex,
    or None if salary is None, blank, or contains no digits.

    Args:
        salary: A salary string (e.g., "50,000", "100,000-150,000") or None.

    Returns:
        The first integer found in the salary string, or None if no digits found.
    """
    if salary is None or not salary or not salary.strip():
        return None

    # Strip commas from the salary string
    cleaned_salary = salary.replace(",", "")

    # Find the first integer in the cleaned string
    match = re.search(r"\d+", cleaned_salary)
    if match:
        return int(match.group())

    return None
