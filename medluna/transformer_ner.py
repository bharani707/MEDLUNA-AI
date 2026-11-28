"""Experimental token classification using a trusted local fine-tuned model.

Base BioBERT/ClinicalBERT checkpoints alone are not trained NER models.
No downloads or remote code execution are enabled.
"""
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=2)
def load_ner(model_path: str):
    from transformers import AutoTokenizer, AutoModelForTokenClassification, pipeline
    path = Path(model_path).expanduser().resolve()
    if not path.is_dir():
        raise ValueError("A local fine-tuned NER checkpoint is required.")
    tokenizer = AutoTokenizer.from_pretrained(str(path), local_files_only=True, trust_remote_code=False)  # nosec B615 - existing local directory only; no Hub download
    model = AutoModelForTokenClassification.from_pretrained(str(path), local_files_only=True,  # nosec B615 - existing local directory only; no Hub download
        trust_remote_code=False, use_safetensors=True)
    if all(str(label).startswith("LABEL_") for label in model.config.id2label.values()):
        raise ValueError("Checkpoint lacks meaningful entity labels.")
    return pipeline("token-classification", model=model, tokenizer=tokenizer,
                    aggregation_strategy="simple", device=-1)

def extract_entities(text: str, model_path: str | None = None, *, engine=None) -> dict:
    if not text.strip():
        return {"status": "empty", "entities": []}
    if engine is None and not model_path:
        return {"status": "model_not_configured", "entities": []}
    if len(text) > 100000:
        return {"status": "input_too_long", "entities": []}
    try:
        predictor = engine if engine is not None else load_ner(model_path)
        entities = []
        # Process individual lines in bounded chunks, retaining exact source offsets.
        offset = 0
        for line in text.splitlines(keepends=True):
            for pos in range(0, len(line), 240):
                chunk = line[pos:pos+240]
                if not chunk.strip():
                    continue
                for item in predictor(chunk):
                    start, end = int(item["start"]), int(item["end"])
                    if not 0 <= start < end <= len(chunk):
                        continue
                    entities.append({"label": str(item["entity_group"]),
                        "text": chunk[start:end], "start": offset+pos+start,
                        "end": offset+pos+end, "model_score": float(item["score"]),
                        "review_required": True})
            offset += len(line)
        return {"status": "experimental", "entities": entities,
                "note": "Uncalibrated scores; chunk boundaries may split entities. Human review required."}
    except Exception as exc:
        return {"status": "model_unavailable", "entities": [], "error_type": type(exc).__name__}
