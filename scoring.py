"""Day 4: completeness, overall score and missing skill detection."""
import re

# Overall score weights (total 100)
WEIGHTS = {"Headline": 10, "Summary": 15, "Experience": 20, "Education": 10,
           "Skills": 10, "Certifications": 5, "Skill match": 30}
# A skill backed by experience counts fully; one that is only listed counts partly
CREDIT = {"proven": 1.0, "listed": 0.6, "missing": 0.0}
GRADES = ((80, "Strong"), (60, "Good"), (40, "Needs work"), (0, "Weak"))


def section_levels(p):
    """How filled each profile section is, from 0 to 1."""
    jobs = p.get("experience", [])
    described = sum(bool(j.get("description", "").strip()) for j in jobs)
    numbered = any(re.search(r"\d", j.get("description", "")) for j in jobs)
    return {
        "Headline": min(len(p.get("headline", "").strip()) / 60, 1),
        "Summary": min(len(p.get("summary", "").split()) / 100, 1),
        "Experience": 0.4 * min(len(jobs) / 2, 1) + 0.4 * (described / len(jobs) if jobs else 0) + 0.2 * numbered,
        "Education": float(bool(p.get("education"))),
        "Skills": min(len(p.get("skills", [])) / 10, 1),
        "Certifications": float(bool(p.get("certifications"))),
    }


ADVICE = {
    "Headline": "Write a 60+ character headline with your role and top skills.",
    "Summary": "Grow your summary to 100+ words with results and numbers.",
    "Experience": "Add 2+ roles or internships with descriptions and measurable results.",
    "Education": "Add your education.",
    "Skills": "List at least 10 skills that you really have.",
    "Certifications": "Add a relevant certification.",
}


def completeness(p):
    """Weighted completeness percent plus a checklist of sections."""
    levels = section_levels(p)
    levels["Name"] = float(p.get("name", "").strip() not in ("", "User"))
    weights = {"Name": 5, "Headline": 15, "Summary": 20, "Experience": 25,
               "Education": 15, "Skills": 15, "Certifications": 5}
    items = [{"section": s, "percent": round(100 * levels[s]),
              "status": "complete" if levels[s] >= 1 else "partial" if levels[s] > 0 else "empty"}
             for s in weights]
    return round(sum(weights[s] * levels[s] for s in weights)), items


def overall_score(p, match):
    """Return (score, grade, breakdown, advice)."""
    levels = section_levels(p)
    levels["Skill match"] = sum(CREDIT[r["status"]] for r in match["rows"]) / match["total"]
    breakdown = [{"section": s, "points": round(w * levels[s], 1), "max": w} for s, w in WEIGHTS.items()]
    score = round(sum(b["points"] for b in breakdown))
    grade = next(label for limit, label in GRADES if score >= limit)
    advice = [ADVICE[s] for s in ADVICE if levels[s] < 1]
    return score, grade, breakdown, advice


def skill_gaps(match):
    """Missing or unproven skills, highest score gain first."""
    each = WEIGHTS["Skill match"] / match["total"]
    gaps = []
    for index, row in enumerate(match["rows"]):
        if row["status"] == "proven":
            continue
        gaps.append({
            "skill": row["skill"],
            # the first five keywords of each industry are treated as core
            "priority": "High" if index < 5 else "Medium",
            "gain": round(each * (1 - CREDIT[row["status"]]), 1),
            "action": "Show it in your experience" if row["status"] == "listed"
                      else "Add it if you have it, otherwise learn it",
        })
    return sorted(gaps, key=lambda g: (g["priority"] != "High", -g["gain"]))
