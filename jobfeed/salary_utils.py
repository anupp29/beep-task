"""Salary parsing utilities."""
import re


def parse_min_salary(salary):
    """
    Extract minimum salary as an integer from a salary string.

    Handles formats like:
    - "15 LPA" -> 15
    - "15-20 LPA" -> 15
    - "15,20,000" (Indian format) -> 1520000
    - "15" -> 15
    - None or empty string -> None

    Returns int or None.
    """
    if salary is None:
        return None

    # Clean and trim the string
    s = str(salary).strip()
    if not s:
        return None

    # Convert to lowercase for case-insensitive matching
    s_lower = s.lower()

    # Remove common currency/unit suffixes
    s_clean = re.sub(r'\s*(lpa|lakh|lac|rupees?|inr|$)', '', s_lower).strip()

    if not s_clean:
        return None

    # Find first number (could be followed by optional decimal part)
    # This handles "15-20", "15,20,000", "15.5", etc.
    match = re.search(r'\d+(?:[.,]\d+)*', s_clean)
    if not match:
        return None

    num_str = match.group(0)

    # Remove all separators (commas, periods used as thousand separators)
    # Keep only the first period if it appears to be a decimal point
    parts = num_str.split('.')
    if len(parts) > 2:
        # Multiple dots, treat all as thousand separators
        num_str = num_str.replace('.', '')
    elif len(parts) == 2 and len(parts[1]) == 2:
        # Two digits after last dot, likely decimal
        num_str = parts[0].replace(',', '') + '.' + parts[1]
    else:
        # Remove commas
        num_str = num_str.replace(',', '')

    try:
        val = float(num_str)
        return int(round(val))
    except (ValueError, TypeError):
        return None
