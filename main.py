import os

from dotenv import load_dotenv

from stages.brevo import send_outreach
from stages.ocean import find_lookalikes
from stages.prospeo import enrich_emails, find_decision_makers
from utils.helpers import (deduplicate_contacts, filter_valid_contacts,
                           print_summary)

load_dotenv()

def main():
    print("\n" + "="*50)
    print("   OUTREACH PIPELINE — Starting up")
    print("="*50 + "\n")

    # single human input
    seed_domain = input("Enter seed domain (e.g. stripe.com): ").strip()

    if not seed_domain:
        print("No domain entered. Exiting.")
        return

    # stage 1 — find lookalike companies
    print(f"\n[Stage 1] Finding lookalike companies for: {seed_domain}")
    domains = find_lookalikes(seed_domain)

    if not domains:
        print("No lookalike companies found. Exiting.")
        return

    # stage 2 — find decision makers
    print(f"\n[Stage 2] Finding decision-makers across {len(domains)} companies...")
    contacts = find_decision_makers(domains)

    if not contacts:
        print("No contacts found. Exiting.")
        return

    # clean up
    contacts = deduplicate_contacts(contacts)
    contacts = filter_valid_contacts(contacts)

    if not contacts:
        print("No valid contacts after filtering. Exiting.")
        return

    # stage 3 — enrich emails via Prospeo
    print(f"\n[Stage 3] Resolving emails for {len(contacts)} contacts via Prospeo...")
    enriched = enrich_emails(contacts)

    if not enriched:
        print("No emails resolved. Exiting.")
        return

    # safety checkpoint
    print_summary(enriched)

    confirm = input("\nSend outreach emails to all contacts above? (yes/no): ").strip().lower()

    if confirm != "yes":
        print("\nAborted. No emails were sent.")
        return

    # stage 4 — send emails
    print(f"\n[Stage 4] Sending outreach emails...")
    send_outreach(enriched)

    print("\n Pipeline complete.")

if __name__ == "__main__":
    main()
