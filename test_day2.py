import json
from pathlib import Path
from app import app
from database import has_skill, unique_skills
from optimizer import analyze
from validator import validate_keywords, validate_profile


def test_keyword_data_valid():
    assert validate_keywords() == []


def test_bad_keyword_data():
    assert len(validate_keywords({"X": ["magic", "magic"]}, {})) == 3


def test_aliases():
    assert has_skill("machine learning", "Built ML pipelines")
    assert has_skill("K8s", "kubernetes")
    assert not has_skill("javascript", "node.js")
    assert unique_skills(["ML", "Machine Learning", " ", "SQL"]) == ["ML", "SQL"]
    assert "machine learning" in analyze({"summary": "ML work"})["keywords_found"]


def test_profile_validation():
    with open(Path(__file__).parent / "sample_profile.json", encoding="utf-8") as fh:
        assert validate_profile(json.load(fh)) == []
    assert len(validate_profile({"name": 1, "skills": "sql", "experience": [{}]})) == 3


def test_web_shows_error():
    res = app.test_client().post("/", data={"experience": "| did things"})
    assert res.status_code == 200 and b"needs a title" in res.data
