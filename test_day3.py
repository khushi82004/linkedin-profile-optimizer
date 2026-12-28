import json
from pathlib import Path

import pytest

from app import app
from nlp import extract_keywords, match_skills, preprocess, segments, suggest_spelling
from optimizer import analyze
from validator import validate_profile

SAMPLES = sorted((Path(__file__).parent / "sample_profiles").glob("*.json"))


def test_preprocessing():
    assert segments("Node.js, C++ and CI/CD. Mail a@b.com") == [["node.js"], ["c++", "and", "ci/cd"], ["mail"]]
    assert preprocess("") == "" and preprocess("the and of") == ""


def test_keywords():
    words = extract_keywords("Computer vision and ML. Machine learning with Python.")
    assert words[0] == "machine learning" and {"computer vision", "python"} <= set(words)
    assert extract_keywords("") == []


def test_skill_matching():
    m = match_skills({"summary": "I use K8s", "skills": ["Docker"]}, "DevOps")
    status = {r["skill"]: r["status"] for r in m["rows"]}
    assert (status["kubernetes"], status["docker"], status["git"]) == ("proven", "listed", "missing")
    assert suggest_spelling(["Pyhton", "Canva"]) == {"Pyhton": "python"}


@pytest.mark.parametrize("path", SAMPLES, ids=lambda p: p.stem)
def test_sample_profiles(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    assert validate_profile(data["profile"]) == []
    r = analyze(data["profile"], data["industry"])
    assert 0 <= r["score"] <= 100 and 0 <= r["skill_match"]["percent"] <= 100


def test_web_shows_match():
    res = app.test_client().post("/", data={"industry": "DevOps", "skills": "Docker, Jenkns"})
    assert res.status_code == 200 and b"Skill match" in res.data and b"Did you mean" in res.data
