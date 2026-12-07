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

- **Automated Tests:** `15/15` passing (`tests/test_feed.py` untouched + `tests/test_search.py` + `tests/test_edge_cases.py`), verified locally, inside a clean zip extraction, and via GitHub Actions CI.
- **Live Functional Suite:** `37/37` HTTP assertions + adversarial probes (`/JOBS`, `/jobs/`, empty params, injection/regex strings) verified against `https://beep-task-anuppatil.vercel.app`.
- **5,000-Request Latency Benchmark (`GET /jobs?city=Pune&q=analyst`):**
  - **Pre-indexed Local Flask (`5,000` sequential):** `5000/5000` OK, `2,438.4 req/s`, `p50 = 0.33 ms`, `p95 = 0.64 ms`, `p99 = 0.94 ms`.
  - **Stateless `search()` (`5,000` sequential):** `136.3 req/s`, `p50 = 6.92 ms`, `p95 = 9.93 ms`, `p99 = 11.97 ms`.
  - **Live Vercel (`500` requests, `10` concurrent unpooled workers):** `497/500` OK (`3` transient burst errors = `0.6%`), `12.5 req/s`, `p50 = 627.3 ms`, `p95 = 1210.9 ms`, `p99 = 1880.8 ms`.

---

## 4. Honest Remaining Scope Notes

- `app.py` uses in-memory mtime indexing (single-process/per-lambda instance); multi-region persistence or dynamic write mutations would move to a shared database (e.g., Postgres with `city` and trigram title indexes).
- `min_years()` handles numeric ranges, month spans, and spelled-out numbers (`zero`–`twenty`), rather than arbitrary compound prose.
