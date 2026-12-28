"""AI LinkedIn Profile Optimizer (DAS task AI-RP-009). No downloads or database needed."""
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from competitor import compare_text
from nlp import extract_keywords, match_skills
from recommend import ACTION_VERBS, BUZZWORDS, recommendations, headline_suggestions, optimization_tips
from scoring import ADVICE, completeness, overall_score, skill_gaps
from database import INDUSTRIES, SOFT, has, has_skill

def full_text(p):
    parts = [p.get("headline", ""), p.get("summary", ""), *p.get("skills", []), *p.get("certifications", [])]
    for e in p.get("experience", []):
        parts += [e.get("title", ""), e.get("description", "")]
    return " . ".join(parts).lower()

def analyze(p, industry="Data Science"):
    text = full_text(p)
    head, summary = p.get("headline", "").strip(), p.get("summary", "").strip()
    skills, exp = p.get("skills", []), p.get("experience", [])
    wanted = INDUSTRIES[industry]
    found = [k for k in wanted if has_skill(k, text)]
    missing = [k for k in wanted if k not in found]
    match = match_skills(p, industry)
    score, grade, breakdown, _ = overall_score(p, match)
    percent, sections = completeness(p)
    gaps = skill_gaps(match)
    return {
        "name": p.get("name", "User"), "industry": industry,
        "completeness": percent, "sections": sections, "score": score, "grade": grade,
        # heuristic: what recruiter search is likely to see (not a LinkedIn metric)
        "visibility": round(50 * len(found) / len(wanted) + 25 * min(len(head) / 60, 1) + 25 * min(len(skills) / 10, 1)),
        "breakdown": breakdown,
        "keywords_found": found, "missing_skills": missing, "skill_gaps": gaps,
        "soft_skills_missing": [x for x in SOFT if not has_skill(x, text)][:3],
        "top_terms": extract_keywords(text), "skill_match": match, "recommendations": recommendations(breakdown, ADVICE, gaps), "tips": optimization_tips(p),
        "headlines": headline_suggestions(p, industry, match), "summary_draft": summary_draft(p, found),
    }

def summary_draft(p, found):
    exp = p.get("experience") or []
    out = []
    if exp:
        out.append(f"I have worked as {' and '.join(dict.fromkeys(e.get('title', '') for e in exp[:2]))}.")
    if p.get("skills"):
        out.append(f"My core skills are {', '.join(p['skills'][:6])}.")
    out += [f"{e['description'].rstrip('.')}." for e in exp[:2] if e.get("description")]
    out.append("[Add one measurable achievement and the role you are looking for.]")
    return " ".join(out)

def compare(p, other_text, industry):
    return compare_text(full_text(p), other_text.lower(), industry)

def advanced_checks(p, result):
    text = full_text(p)
    experience = []
    for e in p.get("experience", []):
        d = e.get("description", "").lower()
        tips = []
        if not set(re.findall(r"[a-z]+", d)) & ACTION_VERBS:
            tips.append("use an action verb such as built or improved")
        if not re.search(r"\d", d):
            tips.append("add a number that shows the result")
        if len(d.split()) < 8:
            tips.append("explain what you did and which tools you used")
        experience.append({"title": e.get("title", ""), "tips": tips})
    # a listed skill is "unproven" if summary, experience and certifications never mention it
    proof = full_text({**p, "skills": [], "headline": ""})
    words = re.findall(r"[a-z]+", text)
    repeated = [w for w in sorted(set(words)) if len(words) >= 40 and len(w) > 3
                and w not in ENGLISH_STOP_WORDS and words.count(w) / len(words) > 0.06]
    gaps = sorted(result["breakdown"], key=lambda b: b["points"] - b["max"])
    return {
        "experience": experience,
        "buzzwords": [b for b in BUZZWORDS if has(b, text)],
        "unproven_skills": [s for s in p.get("skills", []) if not has_skill(s, proof)],
        "repeated_words": repeated,
        "priorities": [{"section": b["section"], "gain": round(b["max"] - b["points"], 1)}
                       for b in gaps if b["max"] > b["points"]][:3],
    }
