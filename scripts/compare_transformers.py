"""Synthetic-only feature extraction smoke experiments, not clinical NER benchmarks."""
import json
import time
import torch
from transformers import AutoTokenizer, AutoModel, LayoutLMv3Model, LayoutLMv3TokenizerFast

TEXT = "Synthetic laboratory report: hemoglobin 12 g/dL."

def experiment(repo, layout=False):
    start = time.perf_counter()
    if layout:
        tokenizer = LayoutLMv3TokenizerFast.from_pretrained(repo)
        model = LayoutLMv3Model.from_pretrained(repo, use_safetensors=True)
        words = TEXT.split()
        boxes = [[20+i*100, 20, 100+i*100, 60] for i in range(len(words))]
        inputs = tokenizer(words, boxes=boxes, return_tensors="pt")
    else:
        tokenizer = AutoTokenizer.from_pretrained(repo, trust_remote_code=False)
        model = AutoModel.from_pretrained(repo, trust_remote_code=False, use_safetensors=True)
        inputs = tokenizer(TEXT, return_tensors="pt")
    model.eval()
    with torch.inference_mode():
        output = model(**inputs).last_hidden_state
    assert torch.isfinite(output).all()
    return {"model": repo, "shape": list(output.shape),
            "parameters": sum(p.numel() for p in model.parameters()),
            "elapsed_seconds_including_load": round(time.perf_counter()-start, 3),
            "task": "feature_extraction_only"}

if __name__ == "__main__":
    results = [experiment("dmis-lab/biobert-base-cased-v1.2"),
               experiment("emilyalsentzer/Bio_ClinicalBERT"),
               experiment("microsoft/layoutlmv3-base", layout=True)]
    print(json.dumps(results, indent=2))
