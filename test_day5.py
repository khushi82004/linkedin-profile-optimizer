from app import app
from optimizer import analyze
from test_day4 import run


def test_empty_profile_gets_all_sections():
    r = run("empty")
    assert len(r["recommendations"]) == 7 and r["tips"] == []
    assert r["headlines"][0]["text"] == "Aspiring DevOps Professional"


def test_biggest_gain_first():
    gains = [x["gain"] for x in run("fresher")["recommendations"]]
    assert gains == sorted(gains, reverse=True)


def test_strong_profile_needs_no_fixes():
    assert run("strong")["recommendations"] == []


def test_headlines_never_invent_skills():
    r = analyze({"skills": ["Docker"]}, "DevOps")
    text = " ".join(h["text"] for h in r["headlines"])
    assert "Docker" in text and "Kubernetes" not in text
    assert all(h["length"] <= 220 for h in r["headlines"])


def test_writing_tips():
    r = analyze({"headline": "x" * 300, "summary": "Passionate developer",
                 "experience": [{"title": "Intern", "description": "Was part of a team"}]})
    assert {t["section"] for t in r["tips"]} == {"Headline", "Summary", "Experience", "Wording"}


def test_web_report():
    res = app.test_client().post("/", data={"industry": "DevOps", "headline": "<script>x</script>"})
    assert res.status_code == 200
    for title in (b"Recommendations", b"Headline suggestions", b"Optimization tips"):
        assert title in res.data
    assert b"<script>x" not in res.data
