"""
Payment reminder demo
---------------------
Reads invoices.csv, finds unpaid invoices past their due date, and emails a
polite reminder to each customer.

SAFE BY DEFAULT: nothing is sent unless you pass --send.

Usage:
    python send_reminders.py                      # dry run: prints the emails
    python send_reminders.py --send --test-to you@gmail.com   # sends ALL emails to you
    python send_reminders.py --send               # sends to real customers

Set these environment variables first (never put passwords in the code):
    SMTP_HOST (default smtp.gmail.com), SMTP_PORT (default 587),
    SMTP_USER, SMTP_PASSWORD (use a Gmail "app password"), BUSINESS_NAME
"""

import argparse
import csv
import os
import smtplib
import ssl
import time
from datetime import date, datetime
from email.message import EmailMessage

BUSINESS_NAME = os.environ.get("BUSINESS_NAME", "Your Business Name")


def load_overdue(path, today):
    """Return a list of unpaid invoices whose due date has passed."""
    overdue = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["paid"].strip().lower() == "yes":
                continue
            due = datetime.strptime(row["due_date"].strip(), "%Y-%m-%d").date()
            if due < today:
                row["days_late"] = (today - due).days
                overdue.append(row)
    return overdue


def build_message(row, sender, to_address):
    """Write one reminder email for one invoice."""
    msg = EmailMessage()
    msg["Subject"] = f"Friendly reminder: invoice {row['invoice_no']}"
    msg["From"] = sender
    msg["To"] = to_address
    msg.set_content(
        f"Hello {row['name']},\n\n"
        f"This is a friendly reminder that invoice {row['invoice_no']} "
        f"for KES {float(row['amount']):,.0f} was due on {row['due_date']} "
        f"({row['days_late']} days ago).\n\n"
        "If you have already paid, please ignore this message and accept "
        "our thanks. If not, we would appreciate payment at your earliest "
        "convenience. Reply to this email if you have any questions.\n\n"
        f"Kind regards,\n{BUSINESS_NAME}"
    )
    return msg


def main():
    parser = argparse.ArgumentParser(description="Send overdue payment reminders.")
    parser.add_argument("--file", default="invoices.csv", help="CSV file to read")
    parser.add_argument("--send", action="store_true", help="actually send emails")
    parser.add_argument("--test-to", help="send every email to this address instead")
    args = parser.parse_args()

    overdue = load_overdue(args.file, date.today())
    print(f"Found {len(overdue)} overdue invoice(s).\n")
    if not overdue:
        return

    user = os.environ.get("SMTP_USER", "sender@example.com")
    sender = f"{BUSINESS_NAME} <{user}>"

    server = None
    if args.send:
        password = os.environ.get("SMTP_PASSWORD")
        if not password:
            raise SystemExit("Set SMTP_USER and SMTP_PASSWORD before using --send.")
        server = smtplib.SMTP(
            os.environ.get("SMTP_HOST", "smtp.gmail.com"),
            int(os.environ.get("SMTP_PORT", "587")),
        )
        server.starttls(context=ssl.create_default_context())
        server.login(user, password)

    try:
        for row in overdue:
            to_address = args.test_to or row["email"]
            msg = build_message(row, sender, to_address)
            if server:
                server.send_message(msg)
                print(f"Sent to {to_address} (invoice {row['invoice_no']})")
                time.sleep(2)  # go gently so the provider doesn't block you
            else:
                print(f"--- DRY RUN: would send to {to_address} ---")
                print(f"Subject: {msg['Subject']}\n{msg.get_content()}\n")
    finally:
        if server:
            server.quit()


if __name__ == "__main__":
    main()
