def deduplicate_contacts(contacts: list) -> list:
    seen = set()
    unique = []

    for contact in contacts:
        person_id = contact.get("person_id")
        linkedin_url = contact.get("linkedin_url")
        name = (contact.get("name") or "").strip().lower()
        domain = (contact.get("domain") or contact.get("company_website") or "").strip().lower()

        if person_id:
            identifier = f"person_id:{person_id}"
        elif linkedin_url:
            identifier = f"linkedin:{linkedin_url.strip().lower()}"
        elif name and domain:
            identifier = f"name_domain:{name}|{domain}"
        elif name:
            identifier = f"name:{name}"
        else:
            identifier = contact.get("email") or ""

        if identifier and identifier not in seen:
            seen.add(identifier)
            unique.append(contact)

    print(f"[Helpers] Deduped: {len(contacts)} → {len(unique)} contacts")
    return unique


def filter_valid_contacts(contacts: list) -> list:
    valid = []

    for contact in contacts:
        if not contact.get("name"):
            print(f"[Helpers] Skipping — no name: {contact}")
            continue
        if not contact.get("linkedin_url"):
            print(f"[Helpers] Skipping {contact['name']} — no LinkedIn URL")
            continue
        valid.append(contact)

    print(f"[Helpers] Valid contacts: {len(valid)} out of {len(contacts)}")
    return valid


def print_summary(contacts: list) -> None:
    print("\n" + "="*50)
    print("FINAL SUMMARY — Contacts ready to email:")
    print("="*50)

    for i, contact in enumerate(contacts, 1):
        print(f"{i}. {contact.get('name')} | {contact.get('title')} | {contact.get('domain')} | {contact.get('email')}")

    print(f"\nTotal: {len(contacts)} emails ready to send")
    print("="*50)
