# Beep Task Notes
**What broke:**
1. `normalize_city`: case-sensitive lookup missed `"Bangalore"`/`"PUNE"` and qualifiers (`"(Hybrid)"`, `", State"`).
2. `min_years`: took `nums[-1]` instead of `nums[0]`, and misread month spans, upper bounds, word numbers, and batch years.
3. `dedupe`: case-sensitive key missed whitespace and city-alias duplicates.
**What changed:**
- Hardened `jobfeed/feed.py` (`normalize_city`, `min_years`, `dedupe`, `search()`) and added pre-indexed Flask `GET /jobs` (`app.py`) + tests.
**What was thrown away:**
- Dropped `difflib` fuzzy city matching (wrongly mapped `"Mangalore"` to `"Bengaluru"`), external `city_aliases.json`, and `pyproject.toml` (broke Vercel `requirements.txt` install).
