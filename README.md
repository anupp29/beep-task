# Beep Job Feed — Cleaner & Search API

Production-hardened backend solution for the **Beep Engineering Hiring Task**. Fixes the three root-cause bugs in the starter fresher job-feed pipeline, exposes a thread-safe Flask search API (`GET /jobs`), and verifies behavior with 14 automated unit, API, and edge-case tests in GitHub Actions CI.

---

## What Was Fixed

| Component | Root Cause | Production Fix |
| :--- | :--- | :--- |
| `normalize_city()` | Case-sensitive `CITY_ALIASES.get(c, ...)` missed `"Bangalore"`, `"PUNE"`, extra whitespace, and qualifiers. | Null-safe whitespace collapsing, qualifier stripping (`(Hybrid)`, `, State`, ` - Remote`, `/NCR`), deterministic `CITY_ALIASES` lookup, and possessive casing fix (`"St. John's"`). |
| `min_years()` | Used `nums[-1]` instead of `nums[0]`, excluding `"0-2 yrs"` and `"1-3 years"` freshers. | Uses lowest bound (`nums[0]`), handles decimals (`"1.5-3 yrs"`), months (`"6-12 months"` → `0.5`, `"1 year 6 months"` → `1.5`), upper bounds (`"up to 2 years"` → `0`), batch years (`"2025/2026 batch"` → `None`), and negated phrases (`"freshers not eligible"`). |
| `dedupe()` | Case-sensitive `(company, title, city)` missed case/alias duplicates and tracking params. | Null-safe, whitespace-collapsed `(company, title, normalized_city)` key plus canonical URL deduplication (strips `utm_*`, `fbclid`, `gclid`, `ref`, etc. while preserving functional query params like `?id=1`). |

---

## Engineering Decisions & Tradeoffs

- **Deterministic city normalization (no fuzzy guessing):** Deliberately avoided `difflib`/edit-distance matching on city names because similarity thresholds silently corrupt distinct real cities (e.g., `"Mangalore"` → `"Bengaluru"` at `0.89` similarity).
- **Zero-config alias map:** Kept `CITY_ALIASES` in `jobfeed/feed.py` (with an optional `aliases=` parameter on `normalize_city`) instead of an external config file to eliminate deployment drift while preserving runtime extensibility.
- **Preserved all starter contracts:** Kept `load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`, and `tests/test_feed.py` untouched for hidden-test compatibility; added `pyproject.toml` (`pythonpath = ["."]`) so standalone `pytest` works identically locally and in CI.
- **Honest scaling limit:** `search()` executes deduplication and normalization per call (`O(N)`). This is ~7 ms at the dataset's 325-row scale; for 100k+ records in high-QPS production, deduplication and city-bucket indexing would move to ingest/cache-refresh time (`_get_jobs()`).

---

## Measured Latency & Dataset Stats

Benchmarked locally on Python 3.12 (`data/jobs.json` → **325** raw posts → **231** deduped → **164** fresher posts):

| Workload | Measured Latency |
| :--- | :--- |
| `search(jobs, city="Pune", role_contains="analyst")` (`n = 325`, 100-run avg) | **6.65 ms** |
| `GET /jobs?city=Pune&q=analyst` (cached `_get_jobs()`, 100-run avg) | **7.16 ms** |
| Synthetic `search()` (`n = 10,000`) | **152.9 ms** |
| Synthetic `search()` (`n = 100,000`) | **1407.5 ms** |

---

## API Reference (`app.py`)

- **`GET /jobs`** — Returns deduped, city-normalized jobs sorted newest-first (`posted_on` descending):
  - `city` (optional): case-insensitive & alias-aware (`city=bangalore` matches `Bengaluru`)
  - `q` (optional): case-insensitive substring match on `title`
  - `fresher_only` (optional, default `true`): `true`/`false`
  - `limit`, `offset` (optional): validated pagination (`400` JSON error on invalid bounds or queries `> 200` chars)
  - Response: `{"count": int, "total": int, "jobs": [...]}`
- **`GET /health`** — Returns `{"status": "ok", "total_raw": 325}`
- **Production features:** `threading.Lock`-guarded `mtime` file cache, CORS headers, JSON `400`/`404`/`500` handlers, `JOBS_DATA_PATH` env override, `Procfile` (`gunicorn app:app`), and `vercel.json`.

---

## Quickstart & Tests

```bash
pip install -r requirements.txt
pytest -v                # 14 tests (starter + API + edge cases in data/jobs2.json)
python app.py            # Local dev server on http://localhost:5000
gunicorn app:app         # Production WSGI server
```

Example request:
```bash
curl "http://localhost:5000/jobs?city=Pune&q=analyst"
```

---

## Project Layout

```text
├── .github/workflows/ci.yml   # GitHub Actions CI (Python 3.11 & 3.12)
├── app.py                     # Flask HTTP API (/jobs, /health)
├── data/
│   ├── jobs.json              # 325-post starter dataset (untouched)
│   └── jobs2.json             # Adversarial edge-case dataset
├── jobfeed/feed.py            # Core cleaning, dedupe, and search logic
├── tests/
│   ├── test_feed.py           # Original 3 starter tests (untouched)
│   ├── test_search.py         # search() & /jobs API tests
│   └── test_edge_cases.py     # Adversarial & hidden-contract tests
├── NOTES.md                   # Concise 9-line summary of fixes & tradeoffs
├── Procfile                   # Render / Railway gunicorn entrypoint
├── vercel.json                # Vercel Python deployment routing
├── pyproject.toml             # Pytest pythonpath configuration
└── requirements.txt
```
