"""Industry keyword and skill databases, plus term matching."""
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "data"
INDUSTRIES = json.loads((DATA / "industry_keywords.json").read_text(encoding="utf-8"))
SKILLS = json.loads((DATA / "skills.json").read_text(encoding="utf-8"))
SOFT = [name for name, info in SKILLS.items() if info["category"] == "soft"]
LOOKUP = {term: name for name, info in SKILLS.items() for term in [name, *info["aliases"]]}


def has(term, text):
    """Whole-term match: 'java' is not in 'javascript', 'js' is not in 'node.js'."""
    return re.search(rf"(?<![a-z0-9])(?<![a-z0-9]\.){re.escape(term)}(?![a-z0-9+#])", text) is not None


def normalize(skill):
    """Canonical name for a skill or alias; unknown skills are returned lower-cased."""
    key = " ".join(skill.lower().split())
    return LOOKUP.get(key, key)


def has_skill(skill, text):
    """True if the text mentions the skill or any of its aliases."""
    name, text = normalize(skill), text.lower()
    return any(has(t, text) for t in [name, *SKILLS.get(name, {}).get("aliases", [])])


def unique_skills(skills):
    """Drop blanks and repeats such as 'ML' + 'Machine Learning', keeping the first spelling."""
    seen = {}
    for s in skills:
        if s.strip():
            seen.setdefault(normalize(s), s.strip())
    return list(seen.values())
