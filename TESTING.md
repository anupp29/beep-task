# Testing Guide

## Exact Verification Commands

Run in order (same checks ABCA runs from `.aidlc/verify.yaml`):

1. **Syntax check:** `python3 -m compileall -q app.py jobfeed tests`
2. **Full test suite:** `uv run --with-requirements requirements.txt --with pytest pytest -v` (CI runs `pytest -v` on Python 3.11 & 3.12)

## Test Layout & Conventions

- `pytest.ini` configures `pythonpath = .` and `testpaths = tests`.
- Existing suites:
  - `tests/test_feed.py` — normalization, experience parsing, deduplication
  - `tests/test_search.py` — filtering, sorting, `/jobs` API behavior
  - `tests/test_edge_cases.py` — boundary inputs, malformed params, headers, status codes
  - `tests/test_health.py` — `/health` endpoint response tests
- **Flask API isolation:** Use `app.test_client()` and mock `app._get_index` or point `JOBS_DATA_PATH` to a temporary file via `monkeypatch.setenv`.
- **No external I/O:** Tests must run offline and deterministically.

## Mandatory Rules

- Every executable code change (`app.py`, `jobfeed/*.py`) must include or update unit tests in `tests/`.
- For bug fixes, add a regression test that fails before the fix and passes after.
- Never weaken, delete, or skip assertions to force tests green.
- Always run both verification commands above and explicitly `git add` newly created test files before committing.
