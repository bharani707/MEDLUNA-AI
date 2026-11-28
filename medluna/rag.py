"""Experimental document QA; no clinical decision support."""
import re
from pathlib import Path
from functools import lru_cache
import numpy as np

@lru_cache(maxsize=2)
def load_encoder(path):
    import torch
    from transformers import AutoTokenizer, AutoModel
    path = str(Path(path).expanduser().resolve(strict=True))
    if not Path(path).is_dir(): raise ValueError('Local model directory required')
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)  # nosec B615 - existing local directory only; no Hub download
    model = AutoModel.from_pretrained(path, local_files_only=True, trust_remote_code=False, use_safetensors=True).eval()  # nosec B615 - existing local directory only; no Hub download
    def encode(texts):
        inputs = tok(texts, padding=True, truncation=True, max_length=256, return_tensors="pt")
        with torch.inference_mode():
            hidden = model(**inputs).last_hidden_state
            mask = inputs["attention_mask"].unsqueeze(-1)
            return ((hidden*mask).sum(1)/mask.sum(1).clamp(min=1)).numpy()
    return encode

@lru_cache(maxsize=2)
def load_generator(path):
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    path = str(Path(path).expanduser().resolve(strict=True))
    if not Path(path).is_dir(): raise ValueError('Local model directory required')
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)  # nosec B615 - existing local directory only; no Hub download
    model = AutoModelForSeq2SeqLM.from_pretrained(path, local_files_only=True, trust_remote_code=False, use_safetensors=True).eval()  # nosec B615 - existing local directory only; no Hub download
    def generate(prompt):
        inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=512)
        return tok.decode(model.generate(**inputs, max_new_tokens=48, min_new_tokens=1, do_sample=False)[0], skip_special_tokens=True)
    return generate

def chunks(text):
    page = 1
    for n, line in enumerate(text.splitlines(), 1):
        marker = re.fullmatch(r"\[Page (\d+)\]", line.strip())
        if marker:
            page = int(marker[1])
            continue
        for offset in range(0, len(line), 400):
            part = line[offset:offset+400].strip()
            if part:
                yield {"page":page,"line":n,"text":part}

def answer(text, question, *, approved=False, encoder=None, generator=None, threshold=0.45):
    result = {"status":"insufficient_evidence","answer":None,"sources":[],"review_required":True}
    if not approved:
        return dict(result,status="approval_required")
    if not question.strip() or len(question)>500 or len(text)>100000:
        return result
    if encoder is None:
        return dict(result,status="model_not_configured")
    rows = list(chunks(text))
    if not rows or len(rows)>500:
        return result
    try:
        vectors = np.asarray(encoder([question]+[r["text"] for r in rows]),dtype=float)
        if vectors.ndim!=2 or len(vectors)!=len(rows)+1 or not np.isfinite(vectors).all():
            return dict(result,status="model_unavailable")
        vectors /= np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-12)
        scores = vectors[1:] @ vectors[0]
        top = [dict(rows[i],similarity=float(scores[i])) for i in np.argsort(-scores)[:3] if scores[i]>=threshold]
        if not top: return result
        result["sources"]=top
        result["status"]="evidence_only"
        if generator is not None:
            # Treat document as untrusted data. Only publish exact source substrings.
            prompt = "Copy a short exact answer from the evidence, or say UNKNOWN. Question: "+question+" Evidence: "+top[0]["text"]
            try:
                candidate = generator(prompt).strip()
            except Exception:
                return dict(result, generation_status="model_unavailable")
            # Numeric result questions must not return a unit-only fragment.
            numeric_result = bool(re.search(r"\b(result|level|value|measurement)\b", question, re.I) and re.search(r"\d", top[0]["text"]))
            if numeric_result and not re.search(r"\d", candidate):
                return dict(result, generation_status="incomplete_numeric_candidate")
            if candidate and candidate.lower()!="unknown" and candidate in top[0]["text"]:
                result.update(status="extractive_candidate",answer=candidate)
        return result
    except Exception:
        return dict(result,status="model_unavailable")
