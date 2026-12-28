import json, sys
from pathlib import Path
HERE = Path(__file__).parent
from optimizer import analyze
from validator import validate_profile
path = sys.argv[1] if len(sys.argv) > 1 else HERE / "sample_profile.json"
with open(path, encoding="utf-8") as fh:
    profile = json.load(fh)
problems = validate_profile(profile)
if problems:
    sys.exit("Profile errors: " + "; ".join(problems))
result = analyze(profile)
print(json.dumps(result, indent=2))
with open(HERE / "report.json", "w", encoding="utf-8") as fh:
    json.dump(result, fh, indent=2)
