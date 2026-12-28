def filter_by_companies(jobs: list[dict], companies: list[str]) -> list[dict]:
    if not companies or all(company.strip() == "" for company in companies):
        return []
    result = []
    for job in jobs:
        company = job.get("company")
        if company is not None and isinstance(company, str):
            company = company.strip().lower()
            for c in companies:
                if c.strip().lower() == company:
                    result.append(job)
                    break
    return result