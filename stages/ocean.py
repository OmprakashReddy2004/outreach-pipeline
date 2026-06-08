import os
from urllib.parse import urlparse

import requests


def _normalize_domain(value: str) -> str:
    value = value.strip().lower()
    if value.startswith(("http://", "https://")):
        value = urlparse(value).netloc or value
    value = value.split("/")[0]
    if value.startswith("www."):
        value = value[4:]
    return value


def find_lookalikes(seed_domain: str) -> list:
    api_key = os.getenv("OCEAN_API_KEY")
    normalized_seed = _normalize_domain(seed_domain)

    url = "https://api.ocean.io/v3/search/companies"
    headers = {
        "X-Api-Token": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "companiesFilters": {
            "lookalikeDomains": [normalized_seed]
        },
        "size": 5
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"[Ocean] Status: {response.status_code}")
        print(f"[Ocean] Response: {response.text[:500]}")  # print first 500 chars
        response.raise_for_status()
        data = response.json()

        companies = data.get("companies", data.get("hits", []))
        domains = []

        for company in companies:
            company_data = company.get("company", company)
            domain = (
                company_data.get("domain")
                or company_data.get("website")
                or company_data.get("rootUrl")
            )
            if domain:
                domain = _normalize_domain(domain)
            if domain and domain != normalized_seed:
                domains.append(domain)

        domains = list(dict.fromkeys(domains))
        print(f"[Ocean] Found {len(domains)} lookalike companies")
        return domains

    except Exception as e:
        print(f"[Ocean] Error: {e}")
        return []
