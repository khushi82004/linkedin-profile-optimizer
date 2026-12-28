import json
from pathlib import Path

from app import app
from optimizer import analyze

FOLDER = Path(__file__).parent / "sample_profiles"


def run(name):
    data = json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8"))
    return analyze(data["profile"], data["industry"])


def test_empty_profile():
    r = run("empty")
    assert (r["score"], r["completeness"], r["grade"]) == (0, 0, "Weak")
    assert len(r["skill_gaps"]) == 9


def test_strong_profile():
    r = run("strong")
    assert (r["score"], r["completeness"], r["grade"]) == (100, 100, "Strong")
    assert r["skill_gaps"] == [] and r["recommendations"] == []


def test_listed_skills_score_less_than_proven():
    r = run("listed_only")
    assert 0 < r["score"] < run("strong")["score"]
    assert all(g["action"] == "Show it in your experience" for g in r["skill_gaps"])
    assert r["skill_gaps"][0]["priority"] == "High"


def test_totals_are_consistent():
    for path in FOLDER.glob("*.json"):
        r = run(path.stem)
        assert sum(b["max"] for b in r["breakdown"]) == 100
        assert r["score"] == round(sum(b["points"] for b in r["breakdown"]))
        assert 0 <= r["completeness"] <= 100


def test_web_report():
    res = app.test_client().post("/", data={"industry": "DevOps", "skills": "Docker"})
    assert res.status_code == 200
    assert b"Profile completeness" in res.data and b"Missing and unproven skills" in res.data
