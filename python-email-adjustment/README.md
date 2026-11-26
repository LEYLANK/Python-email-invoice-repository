# Payment Reminder Email Automation (Demo)

A small Python script that reads a customer invoice spreadsheet (CSV), finds
unpaid invoices past their due date, and sends each customer a polite reminder.

## Features
- Reads invoices from a CSV file (exportable from Excel or Google Sheets)
- Skips paid invoices and invoices not yet due
- Dry-run mode by default, so nothing is sent by accident
- `--test-to` option sends every email to your own address while testing
- Passwords kept in environment variables, never in the code
- No extra libraries needed (Python standard library only)

## How to run
1. Edit `invoices.csv` with your own sample data (use made-up names and emails).
2. Preview the emails: `python send_reminders.py`
3. Set `SMTP_USER`, `SMTP_PASSWORD` (a Gmail app password) and `BUSINESS_NAME`.
4. Test safely: `python send_reminders.py --send --test-to your@email.com`

## Ideas for extending it
Run it daily with cron or Task Scheduler, read from Google Sheets with `gspread`,
or add Swahili message templates.
