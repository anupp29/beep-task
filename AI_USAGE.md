# AI Usage Notes

Notes on how I used AI (Claude and Gemini) during this task, what broke in generated drafts, and what I fixed manually after testing.

## Prompts used

1. Initial fix + API:
   "Read `job-feed-starter`, find why the 3 tests in `tests/test_feed.py` fail without editing them, add `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`, and wire `GET /jobs?city=Pune&q=analyst` in Flask."
2. Edge-case review:
   "Check `feed.py` and `app.py` for real-world data issues: `None`/missing fields, month ranges, negated fresher text, batch years, generic career URLs, and pagination/validation bugs. Build `data/jobs2.json` to test them."
3. Pruning and simplification:
   "Review what we added, drop any risky heuristics (like fuzzy city matching) or unnecessary config files, and keep `NOTES.md` under 10 lines."
4. CI, Vercel deploy, and load check:
   "Add a GitHub Actions workflow (`pytest -v` + live Vercel check), debug the Vercel 500 error, and run a 500-5000 request benchmark locally and against the live URL."

## Bugs caught in AI drafts

- **API returned duplicates:** The first `app.py` draft imported `dedupe()` but never called it, returning 224 rows instead of 176 unique ones on `/jobs`. Fixed by routing through `search()` and later pre-indexing on load.
- **Fuzzy city matching broke real cities:** A `difflib` fallback we tried mapped `"Mangalore"` to `"Bengaluru"` (0.89 string match). Removed it completely.
- **Month ranges misparsed:** Early regex logic turned `"6-12 months"` into `6` years (only matching the `12 months` token). Fixed to parse full `"6-12 months"` spans and `"1 year 6 months"` combos.
- **Senior `"graduate"` / `"max"` strings:** `"3-5 years, CS graduate"` and `"3+ years (max 6 years)"` both returned `0` until `"graduate"` was restricted to no-number strings and `"max"`/`"up to"` was anchored at the start.
- **Vercel 500 on first deploy:** Adding `pyproject.toml` for pytest `pythonpath` caused Vercel's `uv` builder to skip `requirements.txt` and omit Flask. Checked `vercel inspect --logs` and switched to `pytest.ini`.
- **Line limit on `NOTES.md`:** First draft was 16 lines; trimmed to 9 lines to stay under the 10-line cap.

## Verification & honest limits

- **Tests:** `15/15` passing locally, in a fresh zip extract, and in CI.
- **Benchmarks (`GET /jobs?city=Pune&q=analyst`):**
  - Pre-indexed local Flask (`5,000` runs): `2,438.4 req/s` (`p50 = 0.33 ms`, `p95 = 0.64 ms`, `p99 = 0.94 ms`).
  - Stateless `search()` (`5,000` runs): `136.3 req/s` (`p50 = 6.92 ms`, `p99 = 11.97 ms`).
  - Live Vercel (`500` runs, `10` concurrent): `497/500` OK (`3` burst errors), `p50 = 627.3 ms`, `p95 = 1210.9 ms`.
- **Limits:** `app.py` keeps the index in process memory (fine for a read-only JSON feed, not for multi-writer updates without a DB); `min_years()` handles digits, months, and number words (`zero`-`twenty`) rather than full natural language.
