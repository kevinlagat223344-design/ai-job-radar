import sqlite3
from pathlib import Path

DB_PATH = Path("job_radar.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                title TEXT,
                company TEXT,
                location TEXT,
                url TEXT,
                description TEXT,
                posted_at TEXT,
                salary TEXT,
                tags TEXT,
                score INTEGER DEFAULT 0,
                eligibility TEXT DEFAULT 'Unknown',
                first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
                notified INTEGER DEFAULT 0
            )
        """)
        conn.commit()

def save_jobs(jobs):
    inserted = []
    with connect() as conn:
        for job in jobs:
            cur = conn.execute("""
                INSERT OR IGNORE INTO jobs
                (job_id, source, title, company, location, url, description,
                 posted_at, salary, tags, score, eligibility)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job["job_id"], job["source"], job["title"], job["company"],
                job["location"], job["url"], job["description"], job["posted_at"],
                job["salary"], job["tags"], job["score"], job["eligibility"]
            ))
            if cur.rowcount:
                inserted.append(job)
        conn.commit()
    return inserted

def get_jobs(limit=200):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM jobs ORDER BY COALESCE(posted_at, first_seen) DESC LIMIT ?",
            (limit,)
        ).fetchall()

def mark_notified(job_ids):
    if not job_ids:
        return
    with connect() as conn:
        conn.executemany(
            "UPDATE jobs SET notified=1 WHERE job_id=?",
            [(job_id,) for job_id in job_ids]
        )
        conn.commit()
