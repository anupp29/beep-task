# NOTES.md
**What broke:**
1. `normalize_city`: case-sensitive lookup missed `"Bangalore"`/`"PUNE"` and qualifiers (`"(Hybrid)"`, `", State"`).
2. `min_years`: took `nums[-1]` instead of `nums[0]`, misread month spans (`"6-12 months"`), upper bounds, and batch years.
3. `dedupe`: case-sensitive key missed whitespace/alias duplicates and tracking-only URL params (`utm_*`, `fbclid`).
**What changed:**
- Hardened `jobfeed/feed.py` (`normalize_city`, `min_years`, `dedupe`, `search()`) and added Flask `GET /jobs` (`app.py`) + tests.
**What we threw away:**
- Dropped `difflib` fuzzy city matching (silently corrupted `"Mangalore"` into `"Bengaluru"`) and external `city_aliases.json` config to keep deployment zero-config and deterministic.
