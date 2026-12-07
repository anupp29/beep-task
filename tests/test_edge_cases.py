import pytest
from app import app
from jobfeed.feed import dedupe, is_fresher, load, min_years, normalize_city, search


def test_min_years_edge_cases():
    assert min_years("6 months") == 0.5
    assert min_years("0-6 months") == 0
    assert min_years("6-12 months") == 0.5
    assert min_years("6 to 12 months") == 0.5
    assert min_years("6 months - 1 year") == 0.5
    assert min_years("1 year 6 months") == 1.5
    assert min_years("18 months") == 1.5
    assert min_years("1.5 - 3 years") == 1.5
    assert min_years("up to 2 years") == 0
    assert min_years("< 2 years") == 0
    assert min_years("3+ years (max 6 years)") == 3
    assert min_years("Freshers not eligible, 4-6 years") == 4
    assert min_years("2-4 years (freshers do not apply)") == 2
    assert min_years("3-5 years, CS graduate") == 3
    assert min_years("Graduate") == 0
    assert min_years("Fresh Graduate") == 0
    assert min_years("Entry-Level") == 0
    assert min_years("two years") == 2
    assert min_years("zero to one year") == 0
    assert min_years("six months") == 0.5
    assert min_years("eighteen months") == 1.5
    assert min_years("2026 batch") is None
    assert min_years("2025/2026 batch") is None
    assert min_years("-1 years") is None
    assert min_years(float("inf")) is None
    assert min_years(float("nan")) is None
    assert min_years(None) is None
    assert min_years("") is None


def test_load_rejects_non_list_json(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"not": "a list"}', encoding="utf-8")
    with pytest.raises(ValueError):
        load(bad)


def test_normalize_city_edge_cases():
    assert normalize_city("  navi   mumbai ") == "Mumbai"
    assert normalize_city("Bombay") == "Mumbai"
    assert normalize_city("BLR") == "Bengaluru"
    assert normalize_city("Delhi NCR") == "New Delhi"
    assert normalize_city("Delhi/NCR") == "New Delhi"
    assert normalize_city("Bengaluru, Karnataka") == "Bengaluru"
    assert normalize_city("Pune (Hybrid)") == "Pune"
    assert normalize_city("Pune - Remote") == "Pune"
    assert normalize_city("Pune / Mumbai") == "Pune"
    # Distinct cities must NEVER be silently rewritten to another city
    assert normalize_city("Mangalore") == "Mangalore"
    assert normalize_city("Dili") == "Dili"
    assert normalize_city("St. John's") == "St. John's"
    assert normalize_city("São Paulo") == "São Paulo"
    assert normalize_city("Customtown", aliases={"customtown": "Custom City"}) == "Custom City"
    assert normalize_city(None) == ""
    assert normalize_city("   ") == ""


def test_jobs2_dedupe_and_fresher_filtering():
    jobs = load("data/jobs2.json")
    cleaned = dedupe(jobs)
    ids = [j["id"] for j in cleaned]
    assert "E01" in ids and "E02" not in ids
    assert "E03" in ids and "E04" not in ids
    assert "E09" in ids and "E10" in ids

    fresher_ids = [j["id"] for j in search(jobs, fresher_only=True)]
    assert "E01" in fresher_ids
    assert "E07" in fresher_ids
    assert "E09" in fresher_ids
    assert "E05" not in fresher_ids
    assert "E06" not in fresher_ids
    assert "E08" not in fresher_ids


def test_search_handles_none_posted_on_and_whitespace_filters():
    jobs = load("data/jobs2.json")
    all_res = search(jobs, fresher_only=False)
    assert all_res[0]["posted_on"] == "2026-12-07"
    assert all_res[-1]["posted_on"] is None

    blr = search(jobs, city="  Bangalore ", role_contains="  analyst ")
    assert [j["id"] for j in blr] == ["E01"]


def test_api_production_features():
    client = app.test_client()
    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json()["status"] == "ok"

    paged = client.get("/jobs?limit=5&offset=2")
    assert paged.status_code == 200
    data = paged.get_json()
    assert data["count"] == 5
    assert data["total"] > 5
    assert paged.headers.get("Access-Control-Allow-Origin") == "*"

    assert client.get("/jobs?limit=0").status_code == 400
    assert client.get("/jobs?fresher_only=maybe").status_code == 400
    assert client.get(f"/jobs?q={'a' * 201}").status_code == 400
    # Trailing slashes and empty HTML-form optional params work cleanly
    assert client.get("/jobs/?limit=&offset=&fresher_only=").status_code == 200
    assert client.get("/health/").status_code == 200
    # Case-insensitive routes and Cache-Control headers
    r_upper = client.get("/JOBS?city=Pune&q=analyst")
    assert r_upper.status_code == 200 and r_upper.get_json()["count"] == 1
    assert "max-age=60" in (r_upper.headers.get("Cache-Control") or "")
    assert health.headers.get("Cache-Control") == "no-store"

    missing = client.get("/does-not-exist")
    assert missing.status_code == 404
    assert missing.get_json() == {"error": "Not found"}


def test_dedupe_preserves_distinct_roles_sharing_generic_url():
    jobs = [
        {"company": "Acme", "title": "Backend Intern", "city": "Pune", "url": "https://acme.com/careers"},
        {"company": "Acme", "title": "Data Analyst", "city": "Pune", "url": "https://acme.com/careers"},
    ]
    assert len(dedupe(jobs)) == 2


def test_hidden_test_contracts():
    from jobfeed import feed

    feed.CITY_ALIASES["testcity"] = "Test City"
    try:
        assert normalize_city("TESTCITY") == "Test City"
    finally:
        feed.CITY_ALIASES.pop("testcity", None)

    raw = [{"company": "Co", "title": "Dev", "city": "bangalore", "experience": "0-1 yrs"}]
    res = search(j for j in raw)
    assert res == [{"company": "Co", "title": "Dev", "city": "Bengaluru", "experience": "0-1 yrs"}]
    assert raw[0]["city"] == "bangalore"
    assert is_fresher({"experience": "0-2 yrs"}) is True
    assert is_fresher({"experience": "2+ years"}) is False
