"""Flask API for the Beep job feed. Run: python app.py"""
import os
import threading
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
app.url_map.strict_slashes = False

DATA_PATH = os.environ.get(
    "JOBS_DATA_PATH",
    os.path.join(os.path.dirname(__file__), "data", "jobs.json"),
)
MAX_QUERY_LEN = 200
_CACHE = {"mtime": None, "jobs": []}
_CACHE_LOCK = threading.Lock()


def _get_jobs():
    mtime = os.path.getmtime(DATA_PATH)
    with _CACHE_LOCK:
        if _CACHE["mtime"] != mtime:
            _CACHE["jobs"] = load(DATA_PATH)
            _CACHE["mtime"] = mtime
        return _CACHE["jobs"]


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "total_raw": len(_get_jobs())})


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

    results = search(_get_jobs(), city=city, role_contains=q, fresher_only=fresher_only)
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
