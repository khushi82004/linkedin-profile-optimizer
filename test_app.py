import json
from pathlib import Path
from optimizer import analyze, has, compare, INDUSTRIES
from app import app

P = json.loads((Path(__file__).parent / "sample_profile.json").read_text(encoding="utf-8"))

def test_scores():
    for industry in INDUSTRIES:
        for p in (P, {}):
            r = analyze(p, industry)
            assert all(0 <= r[k] <= 100 for k in ("score", "completeness", "visibility"))

def test_matching():
    assert not has("java", "javascript") and has("node.js", "node.js.") and has("ci/cd", "ci/cd")
    assert "sql" in compare({}, "I know SQL", "Data Science")["they_have_you_dont"]

def test_web():
    c = app.test_client()
    assert c.get("/").status_code == 200
    assert b"at least one" in c.post("/", data={}).data
    res = c.post("/", data={"headline": "Dev", "experience": "Intern\nDev | made x", "competitor": "python"})
    assert res.status_code == 200 and b"Competitor comparison" in res.data

def test_advanced():
    from optimizer import advanced_checks
    p = {"summary": "Passionate developer", "skills": ["Java"], "experience": [{"title": "Dev", "description": "Built 3 apps in a team using Python tools"}]}
    x = advanced_checks(p, analyze(p))
    assert x["buzzwords"] == ["passionate"] and x["unproven_skills"] == ["Java"]
    assert x["experience"][0]["tips"] == [] and len(x["priorities"]) == 3
    assert advanced_checks({}, analyze({}))["experience"] == []
