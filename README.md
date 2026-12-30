# AI LinkedIn Profile Optimizer (AI-RP-009)

A Flask web app that scores a LinkedIn profile, finds skill gaps and suggests improvements.
You paste the profile text; there is no LinkedIn login or scraping.

## Features
- Profile completeness, overall score (0-100) and grade
- Keyword extraction and skill matching for 6 industries
- Missing skill detection, prioritised recommendations and writing tips
- Headline suggestions and a summary draft
- Competitor text comparison

## Setup
Requires Python 3.10 or newer.

    git clone <your-repository-url>
    cd <repository-folder>
    pip install -r requirements.txt
    python app.py

Open http:https://linkedin-profile-optimizer-dm4qupt8ag4evovzoiscyx.streamlit.app/.

## Other commands
    python main.py my_profile.json   # command line, writes report.json
    python run_samples.py            # analyze all sample profiles
    python -m pytest                 # run tests

## Project structure
| Path | Purpose |
|---|---|
| app.py | Web routes and form handling |
| optimizer.py | Combines all analysis steps |
| nlp.py | Preprocessing, keyword extraction, skill matching |
| scoring.py | Completeness, score, skill gaps |
| recommend.py | Recommendations, headlines, tips |
| competitor.py | Competitor comparison |
| database.py, data/ | Industry keywords and skill aliases |
| profile_model.py, validator.py | Profile structure and validation |
| templates/index.html | Web page |
| sample_profiles/, test_*.py | Test data and tests |

## Scoring
Headline 10, Summary 15, Experience 20, Education 10, Skills 10, Certifications 5, Skill match 30.
A skill shown in experience, summary or certifications gets full credit; a listed-only skill gets 60%.

## Limitations
Rule-based estimates, not LinkedIn metrics. No model is trained. English text only.

## Live Demo
[Open the Streamlit app](https://linkedin-profile-optimizer-dm4qupt8ag4evovzoiscyx.streamlit.app/)
