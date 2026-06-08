# Outreach Pipeline

This project is a simple Python tool that helps automate outbound sales outreach.

In plain English, it does this:

1. You enter one company website or domain, like `stripe.com`.
2. The app finds similar companies.
3. It finds decision-makers at those companies.
4. It tries to enrich those people with verified email addresses.
5. It shows you the final list and asks for confirmation.
6. If you approve, it sends outreach emails through Brevo.

The goal is to save time on manual prospecting and email sending.

## What It Uses

- **Ocean.io** to find lookalike companies
- **Prospeo** to find decision-makers and verified emails
- **Brevo** to send the outreach emails
- **Python** for the main application logic

## Project Structure

- `main.py` - the entry point that runs the whole pipeline
- `stages/ocean.py` - finds lookalike companies
- `stages/prospeo.py` - finds decision-makers and enriches email addresses
- `stages/brevo.py` - sends the outreach emails
- `utils/helpers.py` - cleans and summarizes contacts
- `requirements.txt` - Python dependencies

## Requirements

- Python 3.12 or newer
- API keys for:
  - Ocean.io
  - Prospeo
  - Brevo

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/OmprakashReddy2004/<repo-name>.git
cd <repo-name>
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a `.env` file

Create a file named `.env` in the project root and add:

```env
OCEAN_API_KEY=your_ocean_api_key
PROSPEO_API_KEY=your_prospeo_api_key
BREVO_API_KEY=your_brevo_api_key
SENDER_NAME=Your Name
SENDER_EMAIL=you@example.com
```

## How To Run

```bash
python main.py
```

Then enter a seed domain when prompted, for example:

```text
stripe.com
```

## What Happens During a Run

### Stage 1: Find Similar Companies

The app searches for companies similar to the domain you entered.

### Stage 2: Find Decision-Makers

It looks for people in leadership or decision-making roles such as:

- CEO
- CTO
- CFO
- COO
- Founder
- Director

### Stage 3: Clean and Filter Contacts

Before email enrichment, the app removes duplicate and invalid contacts.

### Stage 4: Enrich Email Addresses

Prospeo is used to look for verified email addresses.

### Stage 5: Review Before Sending

The app prints a summary of all contacts that are ready to email.
It will not send anything unless you type `yes`.

### Stage 6: Send Outreach Emails

Brevo sends a personalized email to each contact.

## Safety Notes

- The app asks for confirmation before sending emails.
- This helps prevent accidental outreach.
- The project also includes rate-limit handling so API requests are spaced out.

## Troubleshooting

### "No domain entered"

You pressed Enter without typing a domain. Run the app again and enter one.

### "No lookalike companies found"

The Ocean.io search did not return any matches for the seed domain.

### "No contacts found"

Prospeo did not find decision-makers for the companies returned in stage 1.

### "No emails resolved"

No verified email addresses were found for the contacts.

### Emails are not sending

Check that:

- your Brevo API key is correct
- `SENDER_NAME` is set
- `SENDER_EMAIL` is set
- your Brevo account can send from that email address

## Notes For Developers

- The project currently runs as a terminal app.
- It is designed for a single seed domain input.
- You can extend it later with a web UI, CSV export, or CRM integration.

## License

Add a license here if you want this project to be public and reusable.
