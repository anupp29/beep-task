"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import math
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "delhi": "New Delhi",
    "new delhi": "New Delhi",
    "delhi ncr": "New Delhi",
    "ncr": "New Delhi",
    "navi mumbai": "Mumbai",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "calcutta": "Kolkata",
    "madras": "Chennai",
    "trivandrum": "Thiruvananthapuram",
    "cochin": "Kochi",
    "hyd": "Hyderabad",
    "poona": "Pune",
}

_CITY_PARENS_RE = re.compile(r"\([^)]*\)")
_TRACKING_PARAMS = frozenset({
    "fbclid", "gclid", "dclid", "msclkid", "ref", "source",
    "mc_cid", "mc_eid", "igshid",
})
_NOT_FRESHER_RE = re.compile(
    r"\b(?:not\s+(?:for\s+|open\s+to\s+)?freshers?|no\s+freshers?|excluding\s+freshers?"
    r"|freshers?\s+(?:not\s+eligible|need\s+not\s+apply|do\s+not\s+apply|should\s+not\s+apply|not\s+allowed))\b"
)
_FRESHER_RE = re.compile(
    r"\b(?:freshers?|interns?|internship|entry[\s-]?level|trainee|(?:fresh|recent|new)\s+graduate)\b"
)
_GRADUATE_RE = re.compile(r"\bgraduate\b")
_YEAR_MONTH_COMBO_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\s*(?:and\s*)?(\d+(?:\.\d+)?)\s*(?:months?|mos?)\b"
)
_MONTH_RANGE_RE = re.compile(
    r"(\d+(?:\.\d+)?)(?:\s*(?:-|to)\s*(\d+(?:\.\d+)?))?\s*(?:months?|mos?)\b"
)
_UP_TO_PREFIX_RE = re.compile(
    r"^\s*(?:(?:up\s*to|upto|max(?:imum)?|under|below|less\s+than)\b|<)"
)
_YEARS_NUM_RE = re.compile(r"\d+(?:\.\d+)?")
_BATCH_CONTEXT_RE = re.compile(r"\b(?:batch|passout|grad|graduate)\b")
_CALENDAR_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_WORD_NUMS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
    "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13",
    "fourteen": "14", "fifteen": "15", "sixteen": "16", "seventeen": "17",
    "eighteen": "18", "nineteen": "19", "twenty": "20",
}
_WORD_NUM_RE = re.compile(r"\b(?:" + "|".join(_WORD_NUMS) + r")\b")


def _clean_text(value):
    if value is None:
        return ""
    return " ".join(str(value).split())


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array of jobs in {path}, got {type(data).__name__}")
    return data


def normalize_city(city, aliases=None):
    c = _clean_text(city)
    if not c:
        return ""
    # Strip qualifiers like "(Hybrid)", ", Karnataka", " - Remote"
    c = _CITY_PARENS_RE.sub("", c)
    c = c.split(",")[0]
    c = re.split(r"\s+-\s+", c, maxsplit=1)[0]
    # Handle slash-separated cities ("Delhi/NCR" -> "Delhi NCR", "Pune / Mumbai" -> "Pune")
    if "/" in c:
        parts = [_clean_text(p) for p in c.split("/") if _clean_text(p)]
        if len(parts) >= 2 and parts[1].lower() == "ncr":
            c = f"{parts[0]} {parts[1]}"
        elif parts:
            c = parts[0]
    c = _clean_text(c)
    if not c:
        return ""

    lookup = aliases if aliases is not None else CITY_ALIASES
    key = c.lower()
    if key in lookup:
        return lookup[key]
    return re.sub(r"'S\b", "'s", c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    if isinstance(experience, (int, float)) and not isinstance(experience, bool):
        return experience if math.isfinite(experience) and experience >= 0 else None

    e = _clean_text(experience).lower()
    if not e:
        return None
    if re.match(r"^-\s*\d", e):
        return None

    has_rejection = bool(_NOT_FRESHER_RE.search(e))
    if not has_rejection and _FRESHER_RE.search(e):
        return 0

    # Strip calendar-year references like "2025/2026 batch" so they aren't parsed as experience
    cleaned = _CALENDAR_YEAR_RE.sub("", e) if _BATCH_CONTEXT_RE.search(e) else e

    # Convert spelled-out numbers ("two years", "six months") to digits
    cleaned = _WORD_NUM_RE.sub(lambda m: _WORD_NUMS[m.group(0)], cleaned)

    # Convert combined "1 year 6 months" and month spans ("6-12 months", "6 months") to years
    cleaned = _YEAR_MONTH_COMBO_RE.sub(
        lambda m: f" {round(float(m.group(1)) + float(m.group(2)) / 12.0, 2)} years ",
        cleaned,
    )

    def _months_to_years(match):
        yrs = float(match.group(1)) / 12.0
        val = int(yrs) if yrs.is_integer() else round(yrs, 2)
        return f" {val} years "

    cleaned = _MONTH_RANGE_RE.sub(_months_to_years, cleaned)
    nums = _YEARS_NUM_RE.findall(cleaned)
    if not nums:
        if not has_rejection and _GRADUATE_RE.search(e):
            return 0
        return None

    # Upper-bound-only phrasing ("up to 2 years", "< 2 years") accepts 0 years
    if _UP_TO_PREFIX_RE.search(cleaned) and not re.search(r"\d\s*(?:-|to)\s*\d", cleaned):
        return 0

    val = float(nums[0])
    return int(val) if val.is_integer() else val


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    raw = _clean_text(url)
    if not raw:
        return ""
    p = urlparse(raw)
    if not p.scheme and not p.netloc:
        return raw.lower().rstrip("/")
    kept_params = [
        (k, v)
        for k, v in parse_qsl(p.query, keep_blank_values=False)
        if not k.lower().startswith("utm_") and k.lower() not in _TRACKING_PARAMS
    ]
    kept_params.sort()
    path = p.path.rstrip("/") or "/"
    return urlunparse((p.scheme.lower(), p.netloc.lower(), path, "", urlencode(kept_params), ""))


def dedupe(jobs):
    """Remove duplicate posts (same company+title+normalized city; URL fallback when fields are blank)."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        if not isinstance(j, dict):
            continue
        company = _clean_text(j.get("company")).lower()
        title = _clean_text(j.get("title")).lower()
        city = normalize_city(j.get("city")).lower()
        key = (company, title, city)
        canon_url = _canonical_url(j.get("url"))

        if any(key):
            if key in seen_keys:
                continue
            seen_keys.add(key)
        elif canon_url:
            if canon_url in seen_urls:
                continue
            seen_urls.add(canon_url)
        else:
            continue
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]


def format_salary(min_lpa, max_lpa):
    """
    Format salary range as a string based on min_lpa and max_lpa.

    Args:
        min_lpa (float or None): Minimum salary in LPA
        max_lpa (float or None): Maximum salary in LPA

    Returns:
        str: Formatted salary string
    """
    if min_lpa is None and max_lpa is None:
        return "Not disclosed"
    elif min_lpa is not None and max_lpa is None:
        return f"{min_lpa} LPA"
    elif min_lpa is None and max_lpa is not None:
        return f"Up to {max_lpa} LPA"
    else:
        return f"{min_lpa}-{max_lpa} LPA"
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, role keyword, and/or fresher status. Returns list sorted newest first."""
    results = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    if fresher_only:
        results = [j for j in results if is_fresher(j)]

    target_city = normalize_city(city).lower() if _clean_text(city) else ""
    if target_city:
        results = [j for j in results if j["city"].lower() == target_city]

    q = _clean_text(role_contains).lower()
    if q:
        results = [j for j in results if q in _clean_text(j.get("title")).lower()]

    return sorted(results, key=lambda j: str(j.get("posted_on") or ""), reverse=True)
