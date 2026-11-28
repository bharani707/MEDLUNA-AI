"""Synthetic in-process evaluation; not a production capacity test."""
import json,time,tempfile,resource,os,uuid
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import pymupdf as fitz
from fastapi.testclient import TestClient
from medluna.api import create_app
from medluna.agents import Orchestrator

def pdf(body):
    with fitz.open() as d:
        d.new_page().insert_text((72,72),body)
        return d.tobytes()

def main():
    cases=[]
    for i in range(12):
        value=str(10+i/10)
        cases.append((f"Laboratory report\nHemoglobin: {value} g/dL", {("hemoglobin",value,"g/dL")}, "hemoglobin"))
    cases += [("Prescription\nMetformin 500 mg daily",set(),"metformin"),("Office inventory\nChairs and desks",set(),"chairs")]
    cases += [
        ("Laboratory report\nFasting glucose: 98 mg/dL\nHbA1c: 5.6%",{("fasting_glucose","98","mg/dL"),("hba1c","5.6","%")},"glucose"),
        ("Laboratory report\nSerum creatinine: 1.2 mg/dL\nUrea: 25 mg/dL",{("creatinine","1.2","mg/dL"),("urea","25","mg/dL")},"creatinine"),
        ("Laboratory report\nTotal cholesterol: 180 mg/dL\nHDL: 45 mg/dL\nLDL: 100 mg/dL\nTriglycerides: 120 mg/dL",{("total_cholesterol","180","mg/dL"),("hdl_cholesterol","45","mg/dL"),("ldl_cholesterol","100","mg/dL"),("triglycerides","120","mg/dL")},"cholesterol"),
        ("Laboratory report\nHemoglobin\nGlucose: 90 mg/dL",{("fasting_glucose","90","mg/dL")},"glucose"),
        ("Laboratory report\nCreatinine: 88 mmol/L",{("creatinine","88","mmol/L")},"creatinine"),
    ]
    tp=fp=fn=0
    results=[]
    for body,gold,q in cases:
        start=time.perf_counter()
        r=Orchestrator().run(pdf(body),"synthetic.pdf",approved=True,question=q)
        pred={(x["field"],str(x["value"]),x["unit"]) for x in r["fields"]["lab_observations"]}
        tp+=len(pred&gold);fp+=len(pred-gold);fn+=len(gold-pred)
        results.append({"seconds":time.perf_counter()-start,"exact":pred==gold,"review":r["review_required"],"qa_status":r.get("qa",{}).get("status")})
    precision=tp/max(1,tp+fp);recall=tp/max(1,tp+fn)
    concurrency=[]
    with tempfile.TemporaryDirectory() as d:
        with TestClient(create_app(d+"/db.sqlite3","benchmark",database_url=os.getenv("MEDLUNA_DATABASE_URL"))) as client:
            headers={"X-API-Key":"benchmark"}
            data=pdf(cases[0][0])
            def request(_):
                start=time.perf_counter()
                r=client.post("/v1/documents",headers=headers,files={"file":("synthetic.pdf",data)},data={"approved":"true"})
                return r.status_code,time.perf_counter()-start,r.json().get("id")
            for workers in (1,2,4,8):
                start=time.perf_counter();cpu=time.process_time()
                with ThreadPoolExecutor(max_workers=workers) as pool: rows=list(pool.map(request,range(24)))
                elapsed=time.perf_counter()-start
                times=sorted(x[1] for x in rows)
                concurrency.append({"workers":workers,"requests":len(rows),"status_counts":dict(Counter(x[0] for x in rows)),"attempts_per_second":len(rows)/elapsed,"successes_per_second":sum(x[0]==200 for x in rows)/elapsed,"mean_ms":1000*sum(times)/len(times),"max_ms":1000*max(times),"process_cpu_seconds":time.process_time()-cpu})
                for status,_,ident in rows:
                    if status==200: assert client.delete("/v1/documents/"+ident,headers=headers).status_code==200
                assert all(x[0] in (200,429,503) for x in rows),rows
    report={"database":"postgresql" if os.getenv("MEDLUNA_DATABASE_URL") else "sqlite","extraction":{"tp":tp,"fp":fp,"fn":fn,"precision":precision,"recall":recall,"f1":2*precision*recall/max(1e-12,precision+recall)},"end_to_end":results,"concurrency":concurrency,"peak_process_rss_kib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    print(json.dumps(report,indent=2))
    with open("/tmp/medluna-e2e.json","w") as f: json.dump(report,f,indent=2)
if __name__=="__main__":main()
