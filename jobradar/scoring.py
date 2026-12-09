KEYWORDS = {
    "data annotation": 25, "annotation": 18, "ai trainer": 25,
    "ai training": 20, "llm": 15, "model evaluator": 25,
    "response evaluator": 25, "rlhf": 25, "multimodal": 18,
    "image labeling": 18, "video annotation": 18, "data labeling": 20,
    "search quality": 12, "content evaluator": 18, "prompt evaluator": 18,
    "machine learning": 8, "artificial intelligence": 8
}

def score_job(job):
    text = " ".join([
        str(job.get("title", "")), str(job.get("description", "")),
        str(job.get("tags", ""))
    ]).lower()
    score = sum(points for keyword, points in KEYWORDS.items() if keyword in text)
    location = str(job.get("location", "")).lower()
    if "worldwide" in location or "anywhere" in location or "global" in location:
        score += 8
    if "kenya" in location:
        score += 15
    return min(score, 100)
