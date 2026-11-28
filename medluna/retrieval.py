"""Local lexical retrieval baseline; no external model or network calls."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from medluna.extractor import _source_lines

def retrieve_evidence(text: str, query: str, limit: int = 5) -> list[dict]:
    rows = _source_lines(text)
    if not rows or not query.strip() or limit <= 0:
        return []
    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([row["text"] for row in rows])
        scores = cosine_similarity(vectorizer.transform([query]), matrix)[0]
    except ValueError:
        return []
    ranked = sorted(range(len(rows)), key=lambda i: (-scores[i], i))
    return [{**rows[i], "retrieval_score": float(scores[i]),
             "review_required": True} for i in ranked if scores[i] > 0][:limit]
