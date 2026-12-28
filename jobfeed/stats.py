from jobfeed.feed import dedupe, is_fresher, normalize_city

def summarize_jobs(jobs):
    raw_list = list(jobs)
    unique_jobs = dedupe(raw_list)
    total_raw = len(raw_list)
    total_unique = len(unique_jobs)
    total_fresher = sum(is_fresher(j) for j in unique_jobs)

    city_counts = {}
    for j in unique_jobs:
        city = j.get('city')
        if city:
            normalized_city = normalize_city(city)
            city_counts[normalized_city] = city_counts.get(normalized_city, 0) + 1

    sorted_cities = dict(sorted(city_counts.items()))

    return {
        'total_raw': total_raw,
        'total_unique': total_unique,
        'total_fresher': total_fresher,
        'by_city': sorted_cities
    }