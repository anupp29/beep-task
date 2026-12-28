def filter_by_companies(jobs: list[dict], companies: list[str]) -> list[dict]:
    if not companies or all(company.strip() == "" for company in companies):
        return []
    normalized_companies = [company.strip().lower() for company in companies]
    result = []
    for job in jobs:
        company = job.get("company")
        if not company or not isinstance(company, str):
            continue
        normalized_company = company.strip().lower()
        if normalized_company in normalized_companies:
            result.append(job)
    return result