import os
import smtplib
from email.message import EmailMessage
import requests
from dotenv import load_dotenv

load_dotenv()

def format_job(job):
    return (
        f'{job["title"]} — {job["company"]}\n'
        f'Source: {job["source"]}\n'
        f'Location: {job["location"]}\n'
        f'Salary: {job["salary"]}\n'
        f'Relevance score: {job["score"]}/100\n'
        f'Eligibility: {job["eligibility"]}\n'
        f'Apply / inspect: {job["url"]}\n'
    )

def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return False, "Telegram not configured"
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message[:4000], "disable_web_page_preview": True},
        timeout=20
    )
    response.raise_for_status()
    return True, "Telegram sent"

def send_email(subject, message):
    host = os.getenv("SMTP_HOST", "").strip()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    recipient = os.getenv("EMAIL_TO", "").strip()
    if not all([host, username, password, recipient]):
        return False, "Email not configured"
    email = EmailMessage()
    email["Subject"] = subject
    email["From"] = username
    email["To"] = recipient
    email.set_content(message)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587"))) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(email)
    return True, "Email sent"

def notify_new_jobs(jobs):
    if not jobs:
        return []
    outcomes = []
    # Batch alerts to avoid flooding your inbox or Telegram.
    body = "\n\n".join(format_job(job) for job in jobs[:10])
    for label, fn in (
        ("Telegram", lambda: send_telegram("AI JOB RADAR — New opportunities\n\n" + body)),
        ("Email", lambda: send_email("AI Job Radar: new opportunities", body)),
    ):
        try:
            outcomes.append((label, *fn()))
        except Exception as exc:
            outcomes.append((label, False, f"{type(exc).__name__}: {exc}"))
    return outcomes
