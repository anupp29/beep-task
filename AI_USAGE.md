# AI Usage & Engineering Log

This document transparently records how AI tools were used during the task, the defects caught during code review, and the engineering decisions verified before submission.

---

## 1. Engineering Workflow & Prompts Used

AI assistants (Claude and Antigravity / Gemini) were used iteratively as pair-programmers across four focused stages:

1. **Initial Triage & Bug Fixing**
   > *"Inspect `job-feed-starter`, diagnose why the 3 tests in `tests/test_feed.py` fail without editing the tests, and implement `search(jobs, city=None, role_contains=None, fresher_only=True)` plus `GET /jobs?city=Pune&q=analyst`."*
2. **Adversarial Review & Edge-Case Hardening**
   > *"Audit the implementation strictly against hidden-test contracts and production edge cases (`None` fields, months vs. years, negated fresher phrasing, calendar batch years, tracking-param URLs, and thread-safe caching). Build an adversarial test dataset (`data/jobs2.json`) and verify."*
3. **Critique & Scope Pruning**
   > *"Critique the hardened solution honestly—remove overengineered or risky heuristics (such as fuzzy city matching and external alias configs) and ensure `NOTES.md` stays within the 10-line limit."*
4. **CI/CD, Deployment & Load Verification**
   > *"Configure GitHub Actions CI (`pytest -v` + live Vercel endpoint smoke check), fix Vercel dependency resolution (`pytest.ini` vs. `pyproject.toml`), and benchmark 500 local and 500 live HTTPS requests."*

---

## 2. Defects Caught Through Review (Not Blindly Accepted)

Using AI outputs uncritically would have shipped several subtle defects that were caught and fixed through testing and code review:

- **Duplicate rows in initial API draft:** The first API draft imported `dedupe()` without invoking it on `GET /jobs`, returning duplicate postings (`224` returned vs. `176` unique). Fixed by delegating directly to `search()` with city-normalized deduplication.
- **Silent city corruption from fuzzy matching:** An intermediate `difflib.get_close_matches` fallback silently mapped `"Mangalore"` to `"Bengaluru"` (`0.89` string similarity). Removed fuzzy matching entirely in favor of deterministic qualifier stripping + explicit `CITY_ALIASES`.
- **Mixed month/year parsing (`"6-12 months"`):** Initial regexes converted only `"12 months"` and extracted `6` as 6 years. Replaced with full span conversion (`"6-12 months"` → `0.5` years) and year+month combo handling (`"1 year 6 months"` → `1.5` years).
- **Vercel `500 FUNCTION_INVOCATION_FAILED`:** Adding `pyproject.toml` for pytest `pythonpath` caused Vercel's `uv` builder to ignore `requirements.txt` and omit `flask`. Diagnosed via `vercel inspect --logs` and fixed by switching to `pytest.ini`.
- **Policy constraint on `NOTES.md`:** Trimmed an initial 16-line draft down to 9 lines to comply strictly with the `max 10 lines` requirement.

---

## 3. Verification & Benchmark Summary

- **Automated Tests:** `14/14` passing (`tests/test_feed.py` untouched + `tests/test_search.py` + `tests/test_edge_cases.py`), verified locally, inside a clean zip extraction, and via GitHub Actions CI.
- **Live Functional Suite:** `37/37` HTTP assertions passing against `https://beep-task-anuppatil.vercel.app`.
- **500-Request Latency Benchmark (`GET /jobs?city=Pune&q=analyst`):**
  - **Local Flask (`500` sequential):** `500/500` OK, `140.0 req/s`, `p50 = 6.74 ms`, `p95 = 9.34 ms`, `p99 = 10.45 ms`.
  - **Live Vercel (`500` requests, `10` concurrent unpooled workers):** `497/500` OK (`3` transient burst errors = `0.6%`), `12.5 req/s`, `p50 = 627.3 ms`, `p95 = 1210.9 ms`, `p99 = 1880.8 ms` (dominated by fresh TLS handshakes and cross-region RTT rather than Python CPU).

---

## 4. Honest Limitations

- `dedupe()` keys on `(company, title, normalized_city)` or canonical URL; two distinct roles sharing a generic landing-page URL (e.g., `/careers`) would collapse into one.
- `min_years()` uses deterministic regexes rather than NLP, so spelled-out numbers (e.g., `"two years"`) return `None`.
- `search()` runs in `O(N)` per call (~`6.65 ms` at `325` rows, ~`1.4 s` at `100k` synthetic rows); scaling past ~`50k` rows would require pre-deduping and city-indexing at load time plus CDN `Cache-Control` headers.
