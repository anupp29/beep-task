"""Salary-related utility functions."""
import re


def _clean_text(value):
    """Clean and normalize text by collapsing whitespace."""
    if value is None:
        return ""
    return " ".join(str(value).split())


def parse_min_salary(salary_range):
    """
    Parse and extract minimum salary from a salary range string.

    Returns the minimum salary as an integer/float, or None if not found or invalid.
    Example: "10-15 LPA" -> 10, "₹5,00,000 - ₹10,00,000" -> 500000
    """
    if salary_range is None:
        return None

    s = _clean_text(salary_range).lower()
    if not s:
        return None

    # Try to extract numbers, handling common formats like "10-15 LPA", "10 LPA", etc.
    # Remove common currency symbols and words
    s = re.sub(r"[₹$£€]", "", s)
    s = re.sub(r"\blpa\b|\bpa\b", "", s)

    # Find all numbers (including those with commas/periods for thousands separators)
    numbers = re.findall(r"[\d,]+(?:\.[\d]+)?", s)
    if not numbers:
        return None

    # Take the first number and clean it
    first_num = numbers[0].replace(",", "")
    try:
        return float(first_num) if "." in first_num else int(first_num)
    except (ValueError, IndexError):
        return None
