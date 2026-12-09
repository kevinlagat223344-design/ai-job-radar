import requests
from datetime import datetime, timezone
from .scoring import score_job

HEADERS = {"User-Agent": "PersonalJobRadar/0.1 (job discovery; contact: user-configured)"}
TIMEOUT = 20

def clean_html(value):
    # Lightweight display cleanup; source descriptions remain untrusted text.
    import re
    value = re.sub(r"<script.*?</script>", " ", value or "", flags=re.I | re.S)
    value = re.sub(r"<style.*?</style>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()

def normalize(source, raw_id, title, company, location, url, description,
              posted_at="", salary="", tags=""):
    job = {
        "job_id": f"{source}:{raw_id}",
        "source": source,
        "title": title or "Untitled role",
        "company": company or "Not stated",
        "location": location or "Not stated",
        "url": url or "",
        "description": clean_html(description)[:6000],
        "posted_at": posted_at or "",
        "salary": salary or "Not stated",
        "tags": ", ".join(tags) if isinstance(tags, list) else str(tags or ""),
        "eligibility": "Unknown",
    }
    job["score"] = score_job(job)
    return job

def fetch_remotive():
    url = "https://remotive.com/api/remote-jobs?search=AI%20data%20annotation"
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json().get("jobs", [])
    jobs = []
    for x in data:
        jobs.append(normalize(
            "Remotive", x.get("id"), x.get("title"), x.get("company_name"),
            x.get("candidate_required_location"), x.get("url"), x.get("description"),
            x.get("publication_date"), x.get("salary"), x.get("tags", [])
        ))
    return jobs

def fetch_arbeitnow():
    url = "https://www.arbeitnow.com/api/job-board-api"
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json().get("data", [])
    jobs = []
    for x in data:
        text = f'{x.get("title","")} {x.get("description","")} {" ".join(x.get("tags", []))}'
        if any(k in text.lower() for k in (
            "artificial intelligence", "machine learning", "data annot",
            "ai trainer", "llm", "model evaluat", "language model"
        )):
            jobs.append(normalize(
                "Arbeitnow", x.get("slug"), x.get("title"), x.get("company_name"),
                x.get("location"), x.get("url"), x.get("description"),
                str(x.get("created_at", "")), "", x.get("tags", [])
            ))
    return jobs

def fetch_remoteok():
    url = "https://remoteok.com/api"
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json()
    jobs = []
    for x in data:
        if not isinstance(x, dict) or not x.get("id"):
            continue
        text = f'{x.get("position","")} {x.get("description","")} {" ".join(x.get("tags", []))}'
        if any(k in text.lower() for k in (
            "artificial intelligence", "machine learning", "data annot",
            "ai trainer", "llm", "model evaluat", "language model"
        )):
            jobs.append(normalize(
                "RemoteOK", x.get("id"), x.get("position"), x.get("company"),
                x.get("location"), x.get("url"), x.get("description"),
                x.get("date"), x.get("salary", ""), x.get("tags", [])
            ))
    return jobs

def collect_all():
    results, errors = [], []
    for name, fn in (
        ("Remotive", fetch_remotive),
        ("Arbeitnow", fetch_arbeitnow),
        ("RemoteOK", fetch_remoteok),
    ):
        try:
            results.extend(fn())
        except Exception as exc:
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
    return results, errors

def micro1_reference():
    # Micro1 has a candidate opportunities portal; no candidate API is assumed here.
    return {
        "name": "Micro1 Opportunities",
        "url": "https://www.micro1.ai/experts",
        "status": "Manual review in v1 — no candidate API integration confirmed."
    }
