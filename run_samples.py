"""Run every sample profile: python run_samples.py"""
import json
from pathlib import Path

from optimizer import analyze

for path in sorted((Path(__file__).parent / "sample_profiles").glob("*.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    r = analyze(data["profile"], data["industry"])
    print(f"{path.stem:14} score {r["score"]:3} ({r["grade"]})  complete {r["completeness"]:3}%  skill match {r['skill_match']['percent']:3}%  "
          f"keywords: {', '.join(r['top_terms'][:4])}")
