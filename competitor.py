"""Day 6 bonus: compare your profile with a competitor's pasted text."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database import INDUSTRIES, has_skill
from nlp import extract_keywords, preprocess


def text_similarity(mine, theirs):
    """TF-IDF cosine similarity, 0 to 100."""
    docs = [preprocess(mine), preprocess(theirs)]
    if not all(docs):
        return 0.0
    # tokens are already clean; str.split keeps 'r', 'c++' and 'node.js' whole
    m = TfidfVectorizer(analyzer=str.split).fit_transform(docs)
    return min(100.0, round(float(cosine_similarity(m[0], m[1])[0, 0]) * 100, 1))


def compare_text(mine, theirs, industry):
    wanted = INDUSTRIES[industry]
    my = [k for k in wanted if has_skill(k, mine)]
    other = [k for k in wanted if has_skill(k, theirs)]
    return {
        "similarity": text_similarity(mine, theirs),
        "my_count": len(my), "their_count": len(other), "total": len(wanted),
        "shared": [k for k in my if k in other],
        "they_have_you_dont": [k for k in other if k not in my],
        "you_have_they_dont": [k for k in my if k not in other],
        "their_keywords": extract_keywords(theirs, 8),
    }
