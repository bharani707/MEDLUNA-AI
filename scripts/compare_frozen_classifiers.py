"""Same train/test split and classifier head for three frozen encoders."""
import json,time
from pathlib import Path
import numpy as np
import torch
from transformers import AutoTokenizer,AutoModel,LayoutLMv3Model,LayoutLMv3TokenizerFast
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,f1_score
from huggingface_hub import HfApi

TRAIN=[
("laboratory_report","Laboratory results: hemoglobin and glucose"),
("laboratory_report","Blood test report: serum urea"),
("prescription","Prescription: take tablets orally"),
("prescription","Rx: medication dosage and frequency"),
("discharge_summary","Discharge summary: inpatient hospital course"),
("discharge_summary","Discharge advice after admission"),
("clinical_note","Clinical examination and chief complaint"),
("clinical_note","Outpatient visit history and assessment"),
("referral_letter","Referral letter to specialist"),
("referral_letter","Please assess referred patient"),
("unclassified","Office furniture inventory"),
("unclassified","Budget meeting minutes"),
]
def main():
    test=json.loads(Path("evaluation/stage12_cases.json").read_text())
    results=[]
    for repo,layout in [("dmis-lab/biobert-base-cased-v1.2",False),("emilyalsentzer/Bio_ClinicalBERT",False),("microsoft/layoutlmv3-base",True)]:
        api=HfApi()
        info=api.model_info(repo)
        revision=info.sha
        files=api.list_repo_files(repo,revision=revision)
        if not any(n in files for n in ("model.safetensors","model.safetensors.index.json")):
            # The Hub's SafeTensors conversion may be served via a pull-request ref.
            # Discover an actual conversion PR rather than guessing its number.
            from huggingface_hub import get_repo_discussions
            candidates=[d for d in get_repo_discussions(repo) if d.is_pull_request and "safetensors" in d.title.lower()]
            for d in candidates:
                ref=f"refs/pr/{d.num}"
                try:
                    candidate=api.model_info(repo,revision=ref).sha
                    names=api.list_repo_files(repo,revision=candidate)
                except Exception:
                    continue
                if any(n in names for n in ("model.safetensors","model.safetensors.index.json")):
                    revision=candidate
                    break
            else:
                raise RuntimeError(f"No SafeTensors revision available for {repo}")
        start=time.perf_counter()
        tok=(LayoutLMv3TokenizerFast if layout else AutoTokenizer).from_pretrained(repo,revision=revision,trust_remote_code=False)
        model=(LayoutLMv3Model if layout else AutoModel).from_pretrained(repo,revision=revision,use_safetensors=True,trust_remote_code=False).eval()
        load=time.perf_counter()-start
        def embed(text):
            if layout:
                words=text.split()
                inputs=tok(words,boxes=[[0,0,0,0]]*len(words),return_tensors="pt",truncation=True,max_length=128)
            else: inputs=tok(text,return_tensors="pt",truncation=True,max_length=128)
            with torch.inference_mode(): out=model(**inputs).last_hidden_state
            mask=inputs["attention_mask"].unsqueeze(-1)
            return ((out[:,:mask.shape[1]]*mask).sum(1)/mask.sum(1)).cpu().numpy()[0]
        start=time.perf_counter()
        x=np.stack([embed(t) for _,t in TRAIN]); y=[l for l,_ in TRAIN]
        z=np.stack([embed(t["text"]) for t in test])
        clf=LogisticRegression(max_iter=1000,random_state=42).fit(x,y)
        pred=clf.predict(z); gold=[t["label"] for t in test]
        results.append({"model":repo,"revision":revision,"accuracy":accuracy_score(gold,pred),"macro_f1":f1_score(gold,pred,average="macro",zero_division=0),"load_seconds":load,"evaluation_seconds":time.perf_counter()-start,"predictions":pred.tolist()})
        del model,tok
    print(json.dumps({"train":len(TRAIN),"test":len(test),"task":"frozen text features plus logistic regression; layout boxes deliberately neutral","results":results},indent=2))
if __name__=="__main__":main()
