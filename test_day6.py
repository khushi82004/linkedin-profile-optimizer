import json
import time
from pathlib import Path

from app import app
from optimizer import analyze, compare, summary_draft
from validator import validate_keywords

INDUSTRY = "DevOps"


def test_short_text_does_not_crash():
    assert compare({"summary": "R"}, "C", INDUSTRY)["similarity"] == 0.0


def test_competitor_analysis():
    c = compare({"skills": ["Docker", "Git"]}, "Docker and K8s", INDUSTRY)
    assert c["shared"] == ["docker"]
    assert c["they_have_you_dont"] == ["kubernetes"]
    assert c["you_have_they_dont"] == ["git"]
    assert compare({"summary": "docker git"}, "docker git", INDUSTRY)["similarity"] == 100.0


def test_no_repeated_role():
    draft = summary_draft({"experience": [{"title": "Intern"}, {"title": "Intern"}]}, [])
    assert draft.count("Intern") == 1


def test_unusual_and_large_input():
    for text in ("", "मराठी 🚀", "!!! ???", "<b>x</b>", "python " * 5000):
        r = analyze({"summary": text, "headline": text}, INDUSTRY)
        assert 0 <= r["score"] <= 100


def test_performance():
    profile = json.loads((Path(__file__).parent / "sample_profiles/strong.json").read_text(encoding="utf-8"))["profile"]
    start = time.perf_counter()
    for _ in range(20):
        analyze(profile, INDUSTRY)
    assert (time.perf_counter() - start) / 20 < 0.5


def test_web_end_to_end():
    client = app.test_client()
    res = client.post("/", data={"industry": INDUSTRY, "skills": "Docker", "competitor": "Jenkins"})
    assert res.status_code == 200 and b"Only they mention" in res.data
    assert client.post("/", data={"summary": "a" * 300_000}).status_code == 413
    assert validate_keywords() == []
