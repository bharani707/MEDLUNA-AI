import json
from medluna.extractor import extract_fields
cases=[
("Prescription\nMetformin 500 mg 1 tablet twice daily for 30 days oral",{"medication":{("metformin","strength","500 mg"),("metformin","dose","1 tablet"),("metformin","frequency","twice daily"),("metformin","duration","30 days"),("metformin","route","oral")}}),
("Prescription\nAmoxicillin 250 mg once daily\nCetirizine 10 mg SOS",{"medication":{("amoxicillin","strength","250 mg"),("amoxicillin","frequency","once daily"),("cetirizine","strength","10 mg"),("cetirizine","frequency","SOS")}}),
("Age: 42 years\nReport date: 2026-01-15\nBP: 120/80",{"metadata":{("age_years","42"),("document_date","2026-01-15"),("blood_pressure","120/80")}}),
("Patient ID: SYNTHETIC-01\nAge: 27",{"metadata":{("patient_identifier_detected","True"),("age_years","27")}}),
("Office inventory\nNo medication information",{}),
]
def main():
    counts={k:[0,0,0] for k in ("medication","metadata")}
    errors=[]
    for i,(body,gold) in enumerate(cases):
        r=extract_fields(body)
        pred={"medication":{(x["name"],k,str(x[k])) for x in r["medication_extractions"] for k in ("strength","dose","frequency","duration","route") if x[k] is not None},"metadata":{(k,str(r[k])) for k in ("age_years","document_date","blood_pressure","patient_identifier_detected") if r[k] not in (None,False)}}
        for k in counts:
            expected=gold.get(k,set()); actual=pred[k]
            counts[k][0]+=len(expected&actual);counts[k][1]+=len(actual-expected);counts[k][2]+=len(expected-actual)
            if actual!=expected: errors.append({"case":i,"type":k,"extra":sorted(actual-expected),"missing":sorted(expected-actual)})
    print(json.dumps({"fields":{k:{"tp":t,"fp":p,"fn":n,"precision":t/max(1,t+p),"recall":t/max(1,t+n),"f1":2*t/max(1,2*t+p+n)} for k,(t,p,n) in counts.items()},"errors":errors},indent=2))
if __name__=="__main__":main()
