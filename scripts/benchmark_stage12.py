"""Synthetic exploratory evaluation, not clinical validation."""
import json
from io import BytesIO
from time import perf_counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sklearn.metrics import classification_report, confusion_matrix
from medluna.classifier import _keyword_classify, classify_document_with_metadata
from medluna.document_parser import extract_document_text

def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):
            new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]

def run():
    cases=json.loads(Path("evaluation/stage12_cases.json").read_text())
    expected=[x["label"] for x in cases]
    labels=sorted(set(expected)|{"unknown","unclassified"})
    keyword=[_keyword_classify(x["text"])[0] for x in cases]
    report={"scope":"author-created synthetic challenge set; not independent clinical data","cases":len(cases),"labels":labels,"keyword":{"metrics":classification_report(expected,keyword,labels=labels,output_dict=True,zero_division=0),"confusion":confusion_matrix(expected,keyword,labels=labels).tolist()}}
    model=Path("/tmp/medluna-synthetic-model.joblib")
    if model.exists():
        results=[classify_document_with_metadata(x["text"],str(model)) for x in cases]
        if any(x["method"]!="experimental_local_ml_model" for x in results): raise RuntimeError("ML model unavailable")
        pred=[x["label"] for x in results]
        all_labels=sorted(set(labels)|set(pred))
        report["ml"]={"labels":all_labels,"metrics":classification_report(expected,pred,labels=all_labels,output_dict=True,zero_division=0),"confusion":confusion_matrix(expected,pred,labels=all_labels).tolist()}
    ocr=[]
    for x in cases[:6]:
        reference=" ".join(x["text"].split())
        image=Image.new("RGB",(1800,300),"white")
        draw=ImageDraw.Draw(image)
        font=ImageFont.truetype("DejaVuSans.ttf",32)
        draw.text((30,30),x["text"],font=font,fill="black")
        variants={"clean":image,"blur":image.filter(ImageFilter.GaussianBlur(2)),"rotated":image.rotate(3,fillcolor="white"),"low_resolution":image.resize((600,100))}
        for variant,raster in variants.items():
            stream=BytesIO();raster.save(stream,format="PNG")
            start=perf_counter()
            parsed=extract_document_text(stream.getvalue(),"synthetic.png")
            elapsed=perf_counter()-start
            actual=" ".join(" ".join(p.text for p in parsed.pages).split())
            ocr.append({"id":x["id"],"variant":variant,"cer":distance(reference,actual)/len(reference),"wer":distance(reference.split(),actual.split())/len(reference.split()),"seconds":elapsed,"readable":bool(actual)})
    report["ocr"]=ocr
    print(json.dumps(report,indent=2))
    Path("/tmp/medluna-stage12.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__": run()
