import os
import time

import requests


def send_outreach(contacts: list) -> None:
    api_key = os.getenv("BREVO_API_KEY")
    sender_name = os.getenv("SENDER_NAME")
    sender_email = os.getenv("SENDER_EMAIL")

    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "api-key": api_key,
        "Content-Type": "application/json"
    }

    sent = 0
    failed = 0

    for contact in contacts:
        first_name = contact.get("name", "there").split()[0]
        domain = contact.get("domain", "your company")
        title = contact.get("title", "")

        subject = f"Quick question, {first_name}"

        body = f"""Hi {first_name},

I came across {domain} and was impressed by what you're building.

I'm reaching out because we help companies like yours streamline their 
outreach and sales pipeline — saving hours of manual work every week.

Given your role as {title}, I thought this could be directly relevant to you.

Would you be open to a quick 15-minute call this week to explore if there's a fit?

Best,
{sender_name}
"""

        payload = {
            "sender": {
                "name": sender_name,
                "email": sender_email
            },
            "to": [
                {
                    "email": contact.get("email"),
                    "name": contact.get("name")
                }
            ],
            "subject": subject,
            "textContent": body
        }

        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            print(f"[Brevo] Sent → {contact.get('email')}")
            sent += 1

        except Exception as e:
            print(f"[Brevo] Failed → {contact.get('email')}: {e}")
            failed += 1

        time.sleep(1)  # avoid hitting rate limits

    print(f"\n[Brevo] Done. Sent: {sent} | Failed: {failed}")