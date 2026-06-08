def resolve_emails(contacts: list) -> list:
    # emails already returned by Prospeo domain-search
    # just filter contacts that have an email
    enriched = [c for c in contacts if c.get("email")]
    skipped = len(contacts) - len(enriched)

    if skipped:
        print(f"[EmailResolver] Skipped {skipped} contacts with no email")

    print(f"[EmailResolver] {len(enriched)} contacts have emails ready")
    return enriched