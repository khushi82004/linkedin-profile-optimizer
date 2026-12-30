import streamlit as st
from optimizer import INDUSTRIES, analyze, compare, advanced_checks
from database import unique_skills
from validator import validate_profile

st.set_page_config(page_title="LinkedIn Profile Optimizer", page_icon="💼", layout="wide")
st.title("LinkedIn Profile Optimizer")

def lines(s):
    return [x.strip() for x in s.splitlines() if x.strip()]

with st.form("profile"):
    industry = st.selectbox("Target industry", list(INDUSTRIES))
    name = st.text_input("Name")
    headline = st.text_input("Headline")
    summary = st.text_area("Summary")
    skills = st.text_area("Skills (comma separated)")
    experience = st.text_area("Experience (one per line: Title | description)")
    education = st.text_area("Education (one per line)")
    certs = st.text_area("Certifications (one per line)")
    other = st.text_area("Competitor profile text (optional)")
    go = st.form_submit_button("Analyze profile")

if go:
    p = {"name": name.strip() or "User", "headline": headline.strip(), "summary": summary.strip(),
         "skills": unique_skills(skills.split(",")),
         "experience": [dict(zip(("title", "description"), (x.strip() for x in l.split("|", 1)))) for l in lines(experience)],
         "education": lines(education), "certifications": lines(certs)}
    if not any(p[k] for k in p if k != "name"):
        st.error("Add at least one profile detail.")
        st.stop()
    problems = validate_profile(p)
    if problems or len("".join([summary, experience, other])) > 200_000:
        st.error("; ".join(problems) or "That text is too long.")
        st.stop()
    r = analyze(p, industry)
    x = advanced_checks(p, r)

    a, b, c = st.columns(3)
    a.metric("Score", f"{r['score']}/100")
    b.metric("Completeness", f"{r['completeness']}%")
    c.metric("Visibility", f"{r['visibility']}/100")

    st.subheader("Score breakdown")
    for row in r["breakdown"]:
        share = min(max(row["points"] / row["max"], 0.0), 1.0) if row["max"] else 0.0
        st.progress(share, text=f"{row['section']}: {row['points']}/{row['max']}")

    st.subheader("What to improve")
    for tip in r["recommendations"]:
        st.write("- " + str(tip))

    st.subheader("Keywords")
    st.write("**Found:**", ", ".join(r["keywords_found"]) or "none")
    st.write("**Missing:**", ", ".join(r["missing_skills"]) or "none")

    st.subheader("Headline ideas")
    for h in r["headlines"]:
        st.caption(h["style"])
        st.code(h["text"], language=None)
    st.subheader("Summary draft")
    st.write(r["summary_draft"])

    for t in r.get("tips", []):
        st.write(f"**{t['section']}:** {t['tip']}")

    st.subheader("Writing checks")
    for e in x["experience"]:
        st.write(f"**{e['title']}**: {'; '.join(e['tips']) or 'passes these checks'}")
    st.write("Buzzwords:", ", ".join(x["buzzwords"]) or "none")
    st.write("Skills with no supporting mention:", ", ".join(x["unproven_skills"]) or "none")

    if other.strip():
        res = compare(p, other, industry)
        st.subheader("Competitor comparison")
        st.write(f"Text similarity: {res['similarity']}%")
        st.write("They mention, you don't:", ", ".join(res["they_have_you_dont"]) or "nothing")