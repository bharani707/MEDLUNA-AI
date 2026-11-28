import json,time
import fitz
from fhir.resources.R4B.bundle import Bundle
from medluna.agents import Orchestrator

def main():
    body="Synthetic laboratory report\nHemoglobin: 12 g/dL\nDiagnosis: Essential hypertension\nClaim ID: demo-1\nPatient ID: synthetic-p\nProvider ID: demo-provider\nService date: 2026-11-28\nCurrency: INR\nItem amount: 100\nItem amount: 200\nTotal: 300"
    results=[]
    for i in range(3):
        with fitz.open() as doc:
            doc.new_page().insert_text((72,72),body)
            data=doc.tobytes()
        start=time.perf_counter()
        result=Orchestrator().run(data,"synthetic.pdf",approved=True,interoperability=True,claims=True)
        assert result["status"]=="needs_human_review",result
        report=result["interoperability"]
        Bundle.model_validate(report["fhir"])
        assert report["fhir"]["entry"] and report["coding_candidates"][0]["code"]=="I10"
        assert result["claims"]["review"]["status"]=="basic_checks_passed",result["claims"]["review"]
        results.append({"iteration":i+1,"elapsed_seconds":round(time.perf_counter()-start,6),"observations":len(report["fhir"]["entry"]),"coding_candidates":len(report["coding_candidates"]),"claim_status":result["claims"]["review"]["status"]})
    print(json.dumps(results,indent=2))
if __name__=="__main__": main()
