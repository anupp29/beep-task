"""Flask API for the Beep job feed. Run: python app.py"""
from collections import defaultdict
import os
import threading
from flask import Flask, jsonify, request
from jobfeed.feed import _clean_text, dedupe, is_fresher, load, normalize_city

app = Flask(__name__)
app.url_map.strict_slashes = False


class _LowercasePathMiddleware:
    """Normalize HTTP path casing (e.g. /JOBS -> /jobs) at the WSGI boundary."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO")
        if path:
            environ["PATH_INFO"] = path.lower()
        return self.wsgi_app(environ, start_response)


app.wsgi_app = _LowercasePathMiddleware(app.wsgi_app)

DATA_PATH = os.environ.get(
    "JOBS_DATA_PATH",
    os.path.join(os.path.dirname(__file__), "data", "jobs.json"),
)
MAX_QUERY_LEN = 200
_CACHE = {"path": None, "mtime": None, "raw_count": 0, "index": None}
_CACHE_LOCK = threading.Lock()


def _build_index(raw_jobs):
    """Deduplicate, normalize, sort newest-first, and pre-index jobs by city once on load."""
    cleaned = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(raw_jobs)]
    cleaned.sort(key=lambda j: str(j.get("posted_on") or ""), reverse=True)

    fresher = [j for j in cleaned if is_fresher(j)]
    by_city_all = defaultdict(list)
    by_city_fresher = defaultdict(list)
    for j in cleaned:
        c = j["city"].lower()
        by_city_all[c].append(j)
        if is_fresher(j):
            by_city_fresher[c].append(j)

    return {
        "all": cleaned,
        "fresher": fresher,
        "by_city_all": dict(by_city_all),
        "by_city_fresher": dict(by_city_fresher),
    }


def _get_index():
    data_path = os.environ.get("JOBS_DATA_PATH", DATA_PATH)
    mtime = os.path.getmtime(data_path)
    with _CACHE_LOCK:
        if _CACHE["path"] != data_path or _CACHE["mtime"] != mtime or _CACHE["index"] is None:
            raw_jobs = load(data_path)
            _CACHE["path"] = data_path
            _CACHE["mtime"] = mtime
            _CACHE["raw_count"] = len(raw_jobs)
            _CACHE["index"] = _build_index(raw_jobs)
        return _CACHE["index"], _CACHE["raw_count"]


@app.after_request
def add_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    if request.method == "GET" and response.status_code == 200 and request.path in ("/", "/jobs"):
        response.headers.setdefault("Cache-Control", "public, max-age=60, s-maxage=300")
    else:
        response.headers.setdefault("Cache-Control", "no-store")
    return response


@app.route("/health", methods=["GET"])
def health():
    _idx, raw_count = _get_index()
    indexed_count = len(_idx["all"])\n    return jsonify({"status": "ok", "total_raw": raw_count, "indexed_count": indexed_count})


@app.route("/jobs", methods=["GET"])
def jobs_endpoint():
    """
    GET /jobs
    Query params:
      city         - filter by city (case-insensitive, alias-aware)
      q            - filter by role keyword (title contains)
      fresher_only - "true"/"false" (default: true)
      limit        - optional positive integer max results
      offset       - optional non-negative integer offset (default: 0)
    Returns JSON {"count": int, "total": int, "jobs": list} sorted newest first.
    """
    city = request.args.get("city") or None
    q = request.args.get("q") or None
    if (city and len(city) > MAX_QUERY_LEN) or (q and len(q) > MAX_QUERY_LEN):
        return jsonify({"error": f"Query parameters must be <= {MAX_QUERY_LEN} characters"}), 400

    fresher_raw = (request.args.get("fresher_only") or "true").strip().lower()
    if fresher_raw in ("true", "1", "yes"):
        fresher_only = True
    elif fresher_raw in ("false", "0", "no"):
        fresher_only = False
    else:
        return jsonify({"error": "Invalid fresher_only parameter; expected true or false"}), 400

    limit_raw = (request.args.get("limit") or "").strip() or None
    offset_raw = (request.args.get("offset") or "").strip() or "0"
    try:
        offset = int(offset_raw)
        if offset < 0:
            raise ValueError("offset must be >= 0")
        limit = int(limit_raw) if limit_raw is not None else None
        if limit is not None and limit <= 0:
            raise ValueError("limit must be > 0")
    except ValueError as exc:
        return jsonify({"error": f"Invalid pagination parameter: {exc}"}), 400

    idx, _raw_count = _get_index()
    target_city = normalize_city(city).lower() if _clean_text(city) else ""
    if target_city:
        bucket = idx["by_city_fresher"] if fresher_only else idx["by_city_all"]
        results = bucket.get(target_city, [])
    else:
        results = idx["fresher"] if fresher_only else idx["all"]

    q_clean = _clean_text(q).lower()
    if q_clean:
        results = [j for j in results if q_clean in _clean_text(j.get("title")).lower()]

    total = len(results)
    sliced = results[offset : offset + limit] if limit is not None else results[offset:]
    return jsonify({"count": len(sliced), "total": total, "jobs": sliced})


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "name": "Beep Job Feed API",
        "endpoints": {
            "GET /jobs": "Search jobs (params: city, q, fresher_only, limit, offset)",
            "GET /health": "Service health check",
        },
    })


@app.errorhandler(404)
def not_found(_err):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(_err):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
