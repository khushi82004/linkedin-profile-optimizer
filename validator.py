"""Validation for keyword data and profiles. An empty list means valid."""
from database import INDUSTRIES, SKILLS
from profile_model import LIST_FIELDS, TEXT_FIELDS, Profile


def validate_keywords(industries=INDUSTRIES, skills=SKILLS):
    errors, owner = [], {}
    for name, info in skills.items():
        for term in [name, *info.get("aliases", [])]:
            if not term.strip() or term != term.lower():
                errors.append(f"'{term}': must be non-blank lower case")
            if term in owner:
                errors.append(f"'{term}' is used twice ({owner[term]}, {name})")
            owner[term] = name
    for industry, words in industries.items():
        if not words:
            errors.append(f"{industry}: no keywords")
        if len(words) != len(set(words)):
            errors.append(f"{industry}: duplicate keyword")
        errors += [f"{industry}: '{w}' is not in the skill database" for w in words if w not in skills]
    return errors


def validate_profile(p):
    if not isinstance(p, dict):
        return ["profile must be a JSON object"]
    errors = [f"unknown field '{k}'" for k in p if k not in Profile.__annotations__]
    errors += [f"{k} must be text" for k in TEXT_FIELDS if not isinstance(p.get(k, ""), str)]
    for k in LIST_FIELDS:
        v = p.get(k, [])
        if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
            errors.append(f"{k} must be a list of non-blank text")
    jobs = p.get("experience", [])
    if not isinstance(jobs, list):
        return errors + ["experience must be a list"]
    for i, job in enumerate(jobs, 1):
        if not (isinstance(job, dict) and all(isinstance(v, str) for v in job.values())
                and set(job) <= {"title", "description"} and job.get("title", "").strip()):
            errors.append(f"experience {i} needs a title (format: Title | description)")
    return errors
