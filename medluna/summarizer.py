"""Extractive overview that selects source sentences without generating advice."""
import re

KEYWORDS = (
    "diagnosis", "impression", "result", "hemoglobin", "haemoglobin", "glucose",
    "medication", "treatment", "recommendation", "follow up", "discharge",
    "investigation", "chief complaint", "assessment",
)

def summarize_text(text: str, max_sentences: int = 5) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 25]
    if not sentences:
        return ""
    ranked = sorted(
        enumerate(sentences),
        key=lambda item: (sum(term in item[1].lower() for term in KEYWORDS), -item[0]),
        reverse=True,
    )
    chosen = sorted(index for index, _ in ranked[:max_sentences])
    return " ".join(sentences[index] for index in chosen)
