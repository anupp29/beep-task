def count_jobs_by_city(jobs: list[dict]) -> dict[str, int]:
    city_counts = {}
    for job in jobs:
        city = job.get('city')
        if city is not None and isinstance(city, str) and city.strip():
            city_lower = city.strip().lower()
            city_counts[city_lower] = city_counts.get(city_lower, 0) + 1
    return city_counts