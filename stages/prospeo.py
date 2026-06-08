import os
import time
from urllib.parse import urlparse

import requests


_RATE_LIMIT_COOLDOWN_UNTIL = 0.0


def _normalize_domain(value: str) -> str:
    value = value.strip().lower()
    if value.startswith(("http://", "https://")):
        value = urlparse(value).netloc or value
    value = value.split("/")[0]
    if value.startswith("www."):
        value = value[4:]
    return value


def _post_with_retry(url: str, payload: dict, headers: dict, label: str) -> requests.Response:
    max_attempts = 3
    response = None

    for attempt in range(1, max_attempts + 1):
        response = requests.post(url, json=payload, headers=headers)

        if response.status_code != 429:
            return response

        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                sleep_seconds = max(float(retry_after), 30.0)
            except ValueError:
                sleep_seconds = 30.0
        else:
            sleep_seconds = 30.0 * attempt

        print(
            f"[Prospeo] {label} rate limited (429). "
            f"Sleeping {sleep_seconds:.1f}s before retry {attempt}/{max_attempts}..."
        )
        time.sleep(sleep_seconds)

    return response


def _respect_cooldown() -> None:
    global _RATE_LIMIT_COOLDOWN_UNTIL

    remaining = _RATE_LIMIT_COOLDOWN_UNTIL - time.time()
    if remaining > 0:
        print(f"[Prospeo] Cooling down for {remaining:.1f}s before the next request...")
        time.sleep(remaining)


def _register_rate_limit(extra_seconds: float = 60.0) -> None:
    global _RATE_LIMIT_COOLDOWN_UNTIL

    _RATE_LIMIT_COOLDOWN_UNTIL = max(_RATE_LIMIT_COOLDOWN_UNTIL, time.time() + extra_seconds)


def find_decision_makers(domains: list) -> list:
    api_key = os.getenv("PROSPEO_API_KEY")

    url = "https://api.prospeo.io/search-person"
    headers = {
        "X-KEY": api_key,
        "Content-Type": "application/json",
    }

    contacts = []

    for domain in domains:
        _respect_cooldown()
        normalized_domain = _normalize_domain(domain)

        payload = {
            "page": 1,
            "filters": {
                "company": {
                    "websites": {
                        "include": [normalized_domain]
                    }
                },
                "person_job_title": {
                    "include": [
                        "CEO",
                        "CTO",
                        "CFO",
                        "COO",
                        "Founder",
                        "Co-Founder",
                        "President",
                        "Vice President",
                        "VP",
                        "Director",
                    ],
                    "match_mode": "CONTAINS",
                },
                "max_person_per_company": 5,
            },
        }

        try:
            response = _post_with_retry(url, payload, headers, f"search for {normalized_domain}")
            response.raise_for_status()
            data = response.json()

            people = data.get("results", [])

            for person in people:
                person_data = person.get("person", person)
                company_data = person.get("company", {})

                name = person_data.get("full_name") or " ".join(
                    part for part in [
                        person_data.get("first_name", ""),
                        person_data.get("last_name", ""),
                    ] if part
                ).strip()
                title = person_data.get("current_job_title") or ""
                linkedin_url = person_data.get("linkedin_url") or ""
                person_id = person_data.get("person_id") or ""
                company_domain = (
                    company_data.get("domain")
                    or company_data.get("website")
                    or normalized_domain
                )

                if name and linkedin_url:
                    contacts.append({
                        "name": name,
                        "title": title,
                        "linkedin_url": linkedin_url,
                        "domain": _normalize_domain(company_domain),
                        "person_id": person_id,
                        "company_name": company_data.get("name") or "",
                        "company_website": _normalize_domain(company_domain),
                    })

            print(f"[Prospeo] {domain} → {len(people)} contacts found")

        except Exception as e:
            detail = ""
            if isinstance(e, requests.HTTPError) and getattr(e, "response", None) is not None:
                detail = f" | Response: {e.response.text[:500]}"
                if e.response.status_code == 429:
                    _register_rate_limit(60.0)
            print(f"[Prospeo] Failed for {domain}: {e}{detail}")

        time.sleep(5.0)

    print(f"[Prospeo] Total decision-makers found: {len(contacts)}")
    return contacts


def enrich_emails(contacts: list) -> list:
    api_key = os.getenv("PROSPEO_API_KEY")

    url = "https://api.prospeo.io/enrich-person"
    headers = {
        "X-KEY": api_key,
        "Content-Type": "application/json",
    }

    enriched = []

    for contact in contacts:
        _respect_cooldown()
        person_id = contact.get("person_id")
        company_website = contact.get("company_website") or contact.get("domain")

        payload = {
            "only_verified_email": True,
            "data": {
                "person_id": person_id
            }
        }

        if not person_id:
            payload["data"] = {
                "full_name": contact.get("name", ""),
                "company_website": company_website,
                "linkedin_url": contact.get("linkedin_url", ""),
            }

        try:
            response = _post_with_retry(url, payload, headers, f"enrich {contact.get('name')}")
            response.raise_for_status()
            data = response.json()

            person = data.get("person", {})
            email_info = person.get("email", {}) if isinstance(person, dict) else {}
            email = email_info.get("email")

            if email:
                contact["email"] = email
                enriched.append(contact)
                print(f"[Prospeo] {contact.get('name')} → {email}")
            else:
                print(f"[Prospeo] No verified email found for {contact.get('name')}")

        except Exception as e:
            detail = ""
            if isinstance(e, requests.HTTPError) and getattr(e, "response", None) is not None:
                detail = f" | Response: {e.response.text[:500]}"
                if e.response.status_code == 429:
                    _register_rate_limit(60.0)
            print(f"[Prospeo] Email enrichment failed for {contact.get('name')}: {e}{detail}")

        time.sleep(5.0)

    print(f"[Prospeo] Enriched {len(enriched)} emails out of {len(contacts)} contacts")
    return enriched
