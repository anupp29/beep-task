# Beep Job Feed API

Backend solution for the Beep engineering task. Fixes the three failing tests in the starter repo and exposes `search()` over a Flask API (`GET /jobs`), deployed on Vercel with GitHub Actions CI.

- **Live API:** https://beep-task-anuppatil.vercel.app/jobs?city=Pune&q=analyst
- **Health Check:** https://beep-task-anuppatil.vercel.app/health

![Live API Response](docs/live-api.png)

## What was broken and how it is fixed

| Function | Bug in starter code | Fix |
| :--- | :--- | :--- |
| `normalize_city()` | Case-sensitive lookup missed `"Bangalore"` and `"PUNE"`, and left trailing spaces or qualifiers intact. | Collapses whitespace, strips parentheticals and state/remote suffixes (`(Hybrid)`, `, Karnataka`, ` - Remote`, `/NCR`), checks `CITY_ALIASES` case-insensitively, and preserves possessive `'s` casing. |
| `min_years()` | Returned `nums[-1]` instead of `nums[0]`, dropping `"0-2 yrs"` and `"1-3 years"` posts. | Takes the lowest bound (`nums[0]`), converts word numbers (`"two years"` -> `2`, `"six months"` -> `0.5`) and month spans (`"6-12 months"` -> `0.5`, `"1 year 6 months"` -> `1.5`), handles prefix bounds (`"up to 2 years"` -> `0`, `"3+ years (max 6 years)"` -> `3`), strips batch years (`"2025/2026 batch"`), and guards negative/NaN/Inf/negated inputs. |
| `dedupe()` | Case-sensitive `(company, title, city)` missed case and alias duplicates. | Keys on normalized `(company, title, city)` with a canonical URL fallback only when entity fields are blank, so separate roles sharing a generic `/careers` URL are kept. |

## Design notes

- **No fuzzy city matching:** Considered `difflib.get_close_matches` for typos, then removed it after seeing `"Mangalore"` collapse into `"Bengaluru"` at 0.89 similarity. Deterministic cleanup + explicit aliases are safer.
- **Aliases stay in code:** Kept `CITY_ALIASES` inside `jobfeed/feed.py` (with an optional `aliases=` argument on `normalize_city`) rather than managing a separate JSON config file.
- **Hidden-test compatibility:** Kept `load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`, and `tests/test_feed.py` untouched. Added `pytest.ini` (`pythonpath = .`) so plain `pytest` works without `PYTHONPATH=.`.
- **Pre-indexed API reads:** On load or file `mtime` change, `app.py` deduplicates, normalizes, sorts newest-first, and buckets jobs by city (`_build_index()`). That takes `GET /jobs` from `134.1 req/s` (`7.15 ms` p50) to `2,438.4 req/s` (`0.33 ms` p50), while keeping `search()` stateless for direct callers.

## Measured latency

Tested on Python 3.12 against `data/jobs.json` (`325` raw posts -> `231` unique -> `164` fresher posts):

| Benchmark | Throughput | p50 | p95 | p99 | Max |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /jobs?city=Pune&q=analyst` pre-indexed local (`5,000` runs) | 2,438.4 req/s | 0.33 ms | 0.64 ms | 0.94 ms | 123.28 ms |
| `search()` stateless local (`5,000` runs on `325` rows) | 136.3 req/s | 6.92 ms | 9.93 ms | 11.97 ms | 41.45 ms |
| Live Vercel HTTPS (`500` runs, `10` concurrent, `497/500` OK) | 12.5 req/s | 627.3 ms | 1,210.9 ms | 1,880.8 ms | 3,055.0 ms |
| Synthetic `search()` single call (`n = 10,000` / `100,000`) | - | 152.9 ms / 1,407.5 ms | - | - | - |

## Endpoints (`app.py`)

- `GET /jobs` (also `/jobs/`, `/JOBS`):
  - `city`: case-insensitive and alias-aware (`bangalore` matches `Bengaluru`)
  - `q`: case-insensitive substring match against job `title`
  - `fresher_only`: `true` (default) or `false`
  - `limit`, `offset`: optional pagination; blank values fall back to defaults, invalid values or strings over `200` chars return `400` JSON
  - Returns `{"count": int, "total": int, "jobs": [...]}` sorted newest-first, with `Cache-Control: public, max-age=60, s-maxage=300` and CORS headers.
- `GET /health` (also `/health/`): returns `{"status": "ok", "total_raw": 325}` with `Cache-Control: no-store`.

### Filter & parameter examples

```bash
# 1. Default fresher feed (sorted newest-first)
curl "https://beep-task-anuppatil.vercel.app/jobs"

# 2. Filter by city + role keyword (case-insensitive)
curl "https://beep-task-anuppatil.vercel.app/jobs?city=Pune&q=analyst"

# 3. City alias & qualifier normalization (bangalore / BLR / Bengaluru, Karnataka -> Bengaluru)
curl "https://beep-task-anuppatil.vercel.app/jobs?city=bangalore"
curl "https://beep-task-anuppatil.vercel.app/jobs?city=Pune%20(Hybrid)"

# 4. Include non-fresher roles (fresher_only=false | 0 | no)
curl "https://beep-task-anuppatil.vercel.app/jobs?city=Mumbai&fresher_only=false"

# 5. Pagination (limit > 0, offset >= 0)
curl "https://beep-task-anuppatil.vercel.app/jobs?limit=5&offset=10"

# 6. Case-insensitive path & trailing slash
curl "https://beep-task-anuppatil.vercel.app/JOBS/?city=delhi&q=engineer&limit=3"

# 7. Health check
curl "https://beep-task-anuppatil.vercel.app/health"
```

## Running locally

```bash
pip install -r requirements.txt
pytest -v                # 15 tests (starter + search + edge cases)
python app.py            # dev server on http://localhost:5000
gunicorn app:app         # WSGI server
```

```bash
curl "http://localhost:5000/jobs?city=Pune&q=analyst"
```

## Repo layout

```text
.github/workflows/ci.yml   # Python 3.11/3.12 pytest + live Vercel check
app.py                     # Flask API (/jobs, /health)
data/jobs.json             # 325-post starter dataset (untouched)
data/jobs2.json            # Edge-case test dataset
jobfeed/feed.py            # Normalization, dedupe, and search()
tests/test_feed.py         # Original 3 starter tests (untouched)
tests/test_search.py       # search() and /jobs API tests
tests/test_edge_cases.py   # Edge-case and hidden-contract tests
NOTES.md                   # 9-line task summary
AI_USAGE.md                # Prompts used, review catches, and limits
Procfile                   # Gunicorn entrypoint
vercel.json                # Vercel routing
pytest.ini                 # Pytest pythonpath config
requirements.txt
```
