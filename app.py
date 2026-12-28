from flask import Flask, request, render_template
from optimizer import INDUSTRIES, analyze, compare, advanced_checks
from database import unique_skills
from validator import validate_profile

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 200_000  # reject very large pastes
FIELDS = [("name", "Name", 1), ("headline", "Headline", 1), ("summary", "Summary", 5),
          ("skills", "Skills (comma separated)", 2), ("experience", "Experience (one per line: Title | description)", 4),
          ("education", "Education (one per line)", 2), ("certifications", "Certifications (one per line)", 2),
          ("competitor", "Competitor profile text (optional)", 3)]

def lines(s):
    return [x.strip() for x in s.splitlines() if x.strip()]

@app.errorhandler(413)
def too_large(_):
    return render_template("index.html", f={}, r=None, c=None, industries=INDUSTRIES, fields=FIELDS,
                           error="That text is too long. Shorten it and analyze again."), 413

@app.route("/", methods=["GET", "POST"])
def home():
    f, r, c, error = request.form, None, None, None
    keys = ("headline", "summary", "skills", "experience", "education", "certifications")
    if request.method == "POST" and not any(f.get(k, "").strip() for k in keys):
        error = "Add at least one profile detail, such as your headline or skills."
    elif request.method == "POST":
        industry = f.get("industry") if f.get("industry") in INDUSTRIES else "Data Science"
        p = {k: f.get(k, "").strip() for k in ("name", "headline", "summary")}
        p["name"] = p["name"] or "User"
        p["skills"] = unique_skills(f.get("skills", "").split(","))
        p["experience"] = [dict(zip(("title", "description"), (x.strip() for x in l.split("|", 1)))) for l in lines(f.get("experience", ""))]
        p["education"] = lines(f.get("education", ""))
        p["certifications"] = lines(f.get("certifications", ""))
        problems = validate_profile(p)
        if problems:
            error = "; ".join(problems)
        else:
            r = analyze(p, industry)
            r["extra"] = advanced_checks(p, r)
            if f.get("competitor", "").strip():
                c = compare(p, f["competitor"], industry)
    return render_template("index.html", f=f, r=r, c=c, error=error, industries=INDUSTRIES, fields=FIELDS)

if __name__ == "__main__":
    app.run()
