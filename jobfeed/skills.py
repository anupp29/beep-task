"""Extract skills from text using case-insensitive whole-word matching."""
import re


def extract_skills(text: str | None, known_skills: set[str]) -> list[str]:
    """
    Extract skills from text using case-insensitive whole-word regex matching.

    Args:
        text: Text to search for skills. Can be None or empty.
        known_skills: Set of skill names to match against.

    Returns:
        Sorted list of unique lowercase matched skills. Returns [] if text or
        known_skills is empty/None.
    """
    # Return empty list if text or known_skills is empty/None
    if not text or not known_skills:
        return []

    # Normalize text to lowercase
    text_lower = text.lower()

    # Build regex pattern for whole-word matching of all known skills
    # Sort by length descending to match longer skills first (avoid partial matches)
    sorted_skills = sorted(known_skills, key=len, reverse=True)
    escaped_skills = [re.escape(skill.lower()) for skill in sorted_skills]
    # Use lookahead/lookbehind for word boundaries (works with special characters)
    pattern = r"(?<!\w)(" + "|".join(escaped_skills) + r")(?!\w)"

    # Find all matches
    matches = re.findall(pattern, text_lower, re.IGNORECASE)

    # Return sorted unique lowercase matches
    return sorted(set(matches))
