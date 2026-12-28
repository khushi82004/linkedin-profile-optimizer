"""Day 3 NLP: preprocessing, keyword extraction and skill matching."""
import re
from collections import Counter
from difflib import get_close_matches

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from database import INDUSTRIES, LOOKUP, has_skill, normalize

# sklearn treats these as stop words, but they matter in "computer vision", "system design"
STOP = ENGLISH_STOP_WORDS - {"computer", "system"}
# keeps c++, c#, node.js, ci/cd and problem-solving as single tokens
TOKEN = re.compile(r"[a-z][a-z0-9]*(?:[./-][a-z0-9]+)*[+#]*")
NOISE = re.compile(r"https?://\S+|www\.\S+|\S+@\S+")
BREAK = re.compile(r"[,;:|!?()\n]|\.(?=\s|$)")
stemmer = PorterStemmer()


def segments(text):
    """Clean the text and split it into phrases, each a list of tokens."""
    text = NOISE.sub(" ", text.lower())
    return [t for part in BREAK.split(text) if (t := TOKEN.findall(part))]


def preprocess(text):
    """Stemmed tokens without stop words, for similarity scoring."""
    return " ".join(stemmer.stem(w) for seg in segments(text) for w in seg if w not in STOP)


def extract_keywords(text, n=10):
    """Rank 1-3 word phrases. Known skills get a boost and aliases are merged."""
    counts = Counter()
    for seg in segments(text):
        run = []
        for word in [*seg, None]:
            if word is not None and word not in STOP:
                run.append(word)
                continue
            i = 0
            while i < len(run):  # longest known skill first, so it is not split up
                for size in (3, 2, 1):
                    phrase = " ".join(run[i:i + size])
                    if i + size <= len(run) and phrase in LOOKUP:
                        counts[LOOKUP[phrase]] += 1
                        i += size
                        break
                else:
                    if len(run[i]) > 2:
                        counts[run[i]] += 1
                    i += 1
            run = []
    skill_names = set(LOOKUP.values())
    ranked = sorted(counts, key=lambda k: (-(counts[k] + 2 * (k in skill_names)), k))
    return ranked[:n]


def suggest_spelling(skills):
    """Possible typos in the listed skills, e.g. 'Pyhton' -> 'python'."""
    found = {}
    for skill in skills:
        key = normalize(skill)
        if key not in LOOKUP and len(key) >= 5:
            close = get_close_matches(key, LOOKUP, n=1, cutoff=0.8)
            if close:
                found[skill] = LOOKUP[close[0]]
    return found


def match_skills(profile, industry):
    """Label each industry skill: proven, listed or missing."""
    proof = [profile.get("summary", ""), *profile.get("certifications", [])]
    for job in profile.get("experience", []):
        proof += [job.get("title", ""), job.get("description", "")]
    proof = " . ".join(proof)
    listed = " . ".join([profile.get("headline", ""), *profile.get("skills", [])])
    rows = [{"skill": s, "status": "proven" if has_skill(s, proof)
             else "listed" if has_skill(s, listed) else "missing"} for s in INDUSTRIES[industry]]
    matched = sum(r["status"] != "missing" for r in rows)
    return {"percent": round(100 * matched / len(rows)), "matched": matched, "total": len(rows),
            "rows": rows, "typos": suggest_spelling(profile.get("skills", []))}
