"""Day 5: recommendations, headline suggestions and optimization tips."""
import re

from database import has

HEADLINE_LIMIT, ABOUT_LIMIT = 220, 2600  # LinkedIn character limits
ACTION_VERBS = {"achieved", "analyzed", "automated", "built", "created", "delivered", "deployed", "designed",
                "developed", "implemented", "improved", "increased", "led", "managed", "optimized", "reduced", "trained"}
BUZZWORDS = ["hardworking", "passionate", "go-getter", "team player", "detail oriented", "results driven", "guru", "ninja"]
EXAMPLES = {
    "Headline": "Python Developer | REST APIs, SQL, Docker",
    "Summary": "Say who you are, what you built, one result with a number and the role you want.",
    "Experience": "Built a sales dashboard that cut weekly report time by 30%.",
    "Education": "BE Computer Engineering, college name, year",
    "Skills": "Add tools you have used in projects, such as Git or SQL.",
    "Certifications": "A course certificate related to your target role.",
    "Skill match": "Mention the skill inside a project or job description.",
}
NAMES = {"ai": "AI", "nlp": "NLP", "sql": "SQL", "aws": "AWS", "gcp": "GCP", "siem": "SIEM", "ci/cd": "CI/CD",
         "rest api": "REST API", "node.js": "Node.js", "javascript": "JavaScript", "pytorch": "PyTorch",
         "tensorflow": "TensorFlow", "generative ai": "Generative AI"}


def pretty(skill):
    return NAMES.get(skill, skill.title())


def recommendations(breakdown, advice, gaps):
    """One action per weak section, biggest score gain first."""
    items = []
    for row in breakdown:
        section, gain = row["section"], round(row["max"] - row["points"], 1)
        if gain <= 0:
            continue
        if section == "Skill match":
            names = ", ".join(pretty(g["skill"]) for g in gaps[:4])
            action = f"Prove or build these skills, adding only what is true: {names}."
        else:
            action = advice[section]
        items.append({"section": section, "gain": gain, "action": action, "example": EXAMPLES[section],
                      "priority": "High" if gain >= 8 else "Medium" if gain >= 4 else "Low"})
    return sorted(items, key=lambda x: -x["gain"])


def headline_suggestions(p, industry, match):
    """Headlines built only from what the profile already says."""
    jobs = p.get("experience") or []
    role = (jobs[0].get("title", "").strip() if jobs else "") or f"Aspiring {industry} Professional"
    rows = sorted(match["rows"], key=lambda r: r["status"] != "proven")
    skills = [pretty(r["skill"]) for r in rows if r["status"] != "missing"][:3]
    skills = skills or p.get("skills", [])[:3]
    options = [("Short", role)]
    if skills:
        options = [("Role and skills", f"{role} | {' | '.join(skills)}"),
                   ("Sentence", f"{role} skilled in {', '.join(skills)}"),
                   ("Industry focus", f"{role} focused on {industry} | {', '.join(skills[:2])}")]
    if p.get("certifications"):
        options.append(("Certified", f"{role} | {p['certifications'][0]}"))
    return [{"style": s, "text": t[:HEADLINE_LIMIT], "length": len(t[:HEADLINE_LIMIT])} for s, t in options]


def optimization_tips(p):
    """Writing tips that improve readability, separate from the score."""
    head, summary = p.get("headline", "").strip(), p.get("summary", "").strip()
    jobs = p.get("experience", [])
    text = " . ".join([head, summary, *(j.get("description", "") for j in jobs)]).lower()
    tips = []

    def add(section, message):
        tips.append({"section": section, "tip": message})

    if len(head) > HEADLINE_LIMIT:
        add("Headline", f"Shorten it to {HEADLINE_LIMIT} characters or fewer.")
    if len(summary) > ABOUT_LIMIT:
        add("Summary", f"Shorten it to {ABOUT_LIMIT} characters or fewer.")
    if summary and not re.search(r"\bI\b", summary):
        add("Summary", "Write in the first person so it sounds like you.")
    if summary and not re.search(r"\d", summary):
        add("Summary", "Add one number, such as projects completed or time saved.")
    for job in jobs:
        first = re.findall(r"[a-z]+", job.get("description", "").lower())[:1]
        if first and first[0] not in ACTION_VERBS:
            add("Experience", f"{job.get('title', 'Role')}: start with an action verb such as Built or Improved.")
    vague = [b for b in BUZZWORDS if has(b, text)]
    if vague:
        add("Wording", f"Replace vague words ({', '.join(vague)}) with an example of what you did.")
    return tips
