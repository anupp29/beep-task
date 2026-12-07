from app import app
from jobfeed.feed import load, search


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="Pune", role_contains="analyst")
    assert len(results) >= 1
    assert all(j["city"] == "Pune" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_dedupe():
    jobs = load("data/jobs.json")
    results = search(jobs, city="Bangalore")
    assert len(results) > 0
    assert all(j["city"] == "Bengaluru" for j in results)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"].lower()) for j in results]
    assert len(keys) == len(set(keys))


def test_search_fresher_only_false():
    jobs = load("data/jobs.json")
    fresher = search(jobs, fresher_only=True)
    all_jobs = search(jobs, fresher_only=False)
    assert len(all_jobs) > len(fresher)


def test_api_jobs_endpoint():
    client = app.test_client()
    resp = client.get("/jobs?city=Pune&q=analyst")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["count"] == len(data["jobs"])
    assert data["count"] >= 1
    assert all(j["city"] == "Pune" for j in data["jobs"])
