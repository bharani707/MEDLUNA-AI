"""Simple extractive summary; no generative clinical interpretation."""
import re

def summarize_text(text: str, max_sentences: int = 4) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 25]
    if not sentences:
        return ""
    keywords = ("diagnosis", "impression", "result", "hemoglobin", "glucose", "medication", "treatment", "recommendation", "follow up", "discharge")
    ranked = sorted(enumerate(sentences), key=lambda item: (sum(k in item[1].lower() for k in keywords), -item[0]), reverse=True)
    chosen = sorted(index for index, _ in ranked[:max_sentences])
    return " ".join(sentences[i] for i in chosen)
