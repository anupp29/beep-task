# Testing Guide

- **Run all tests:** `uv run --with-requirements requirements.txt --with pytest pytest -v` (CI runs `pytest -v` on Python 3.11 & 3.12).
- **Test layout:** Put unit and API tests in `tests/test_*.py` (`pytest.ini` sets `pythonpath = .` and `testpaths = tests`).
- **Flask API isolation:** Use `app.test_client()` and point `JOBS_DATA_PATH` to a temporary file via `monkeypatch.setenv` when testing data mutations.
- **Protected CI contract (`live-endpoint-check`):** Do NOT change `GET /health` response shape — CI strictly asserts `{"status": "ok", "total_raw": 325}`.
- **Rules:** Every executable code change must include or update unit tests in `tests/`. Never weaken or skip failing assertions.
