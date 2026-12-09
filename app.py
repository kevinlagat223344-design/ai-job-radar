import streamlit as st
from dotenv import load_dotenv
from jobradar.db import init_db, save_jobs, get_jobs, mark_notified
from jobradar.collectors import collect_all, micro1_reference
from jobradar.alerts import notify_new_jobs

load_dotenv()
st.set_page_config(page_title="AI Job Radar", page_icon="📡", layout="wide")
init_db()

st.title("📡 AI Job Radar")
st.caption("Personal job discovery for AI training, data annotation and model evaluation roles.")

with st.sidebar:
    st.header("Your radar")
    st.write("Location focus: **Kenya**")
    st.write("Alerts: **Telegram + email**")
    st.write("Application mode: **Manual approval**")
    st.divider()
    st.subheader("Micro1")
    micro = micro1_reference()
    st.write(micro["status"])
    st.link_button("Open Micro1 opportunities", micro["url"])
    st.caption("Candidate account integration is not assumed. We will add it only through an authorized route.")

col1, col2 = st.columns([1, 3])
with col1:
    refresh = st.button("🔄 Scan job sources", type="primary", use_container_width=True)
with col2:
    st.info("Version 1 scans public job APIs when you press the button. Scheduled background scans and community connectors come in the next stages.")

if refresh:
    with st.spinner("Checking public job sources..."):
        found, errors = collect_all()
        new_jobs = save_jobs(found)
        outcomes = notify_new_jobs(new_jobs)
    st.success(f"Scan complete. Found {len(found)} matching listings; {len(new_jobs)} were new.")
    for label, ok, detail in outcomes:
        (st.success if ok else st.warning)(f"{label}: {detail}")
    if any(ok for _, ok, _ in outcomes):
        mark_notified([j["job_id"] for j in new_jobs])
    for error in errors:
        st.warning(error)

jobs = get_jobs()
st.subheader(f"Saved opportunities ({len(jobs)})")
query = st.text_input("Filter jobs", placeholder="e.g. annotator, evaluator, Swahili, remote")
min_score = st.slider("Minimum relevance score", 0, 100, 10)
filtered = []
for job in jobs:
    if job["score"] < min_score:
        continue
    haystack = f'{job["title"]} {job["company"]} {job["location"]} {job["description"]}'.lower()
    if query and query.lower() not in haystack:
        continue
    filtered.append(job)

if not filtered:
    st.write("No saved jobs match these filters yet. Run a scan to collect listings.")
for job in filtered:
    with st.container(border=True):
        c1, c2 = st.columns([4, 1])
        with c1:
            st.markdown(f"**{job['title']}**")
            st.caption(f"{job['company']} · {job['source']} · {job['location']}")
        with c2:
            st.metric("Score", f"{job['score']}/100")
        st.write(f"**Salary:** {job['salary']}  |  **Eligibility:** {job['eligibility']}")
        st.write((job["description"] or "No description supplied.")[:700] + ("…" if len(job["description"] or "") > 700 else ""))
        if job["url"]:
            st.link_button("Open original listing", job["url"])

st.divider()
st.caption("Important: relevance scores are preliminary keyword matches, not an AI judgment or proof that a job is legitimate. Confirm location eligibility, current status and employer identity on the original listing before applying.")
