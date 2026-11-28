"""Experimental FHIR R4 export; no clinical or billing authorization."""
import math
import re
from medluna.extractor import extract_fields

# Limited illustrative mappings, requiring specimen/method confirmation.
LOINC = {"hemoglobin":("718-7","g/dL"),"creatinine":("2160-0","mg/dL"),
         "total_cholesterol":("2093-3","mg/dL"), "hba1c":("4548-4","%"), "hdl_cholesterol":("2085-9","mg/dL"), "triglycerides":("2571-8","mg/dL")}
LOINC_NAMES = {"718-7":"Hgb Bld-mCnc","2160-0":"Creat SerPl-mCnc","2093-3":"Cholest SerPl-mCnc","4548-4":"HbA1c MFr Bld","2085-9":"HDLc SerPl-mCnc","2571-8":"Trigl SerPl-mCnc"}
ICD10 = {"essential hypertension":"I10","type 2 diabetes mellitus without complications":"E11.9","asthma, unspecified":"J45.9","nonallergic asthma":"J45.1","emphysema, unspecified":"J43.9"}

def coding_candidates(text):
    """Only explicit diagnosis lines; no inference from labs or medication."""
    candidates=[]
    page=1
    for n,line in enumerate(text.splitlines(),1):
        marker=re.fullmatch(r"\[Page (\d+)\]",line.strip())
        if marker:
            page=int(marker[1])
            continue
        match=re.fullmatch(r"\s*diagnosis\s*:\s*(.*?)\s*",line,re.I)
        if match and match[1].lower() in ICD10:
            candidates.append({"system":"http://hl7.org/fhir/sid/icd-10","code":ICD10[match[1].lower()],
                               "page":page,"line":n,"evidence":line.strip(),"review_required":True})
    return candidates

def export_observations(fields, *, approved=False):
    if not approved:
        raise ValueError("approval_required")
    entries=[]
    for row in fields.get("lab_observations",[]):
        if row.get("unit_inferred") is not False:
            continue
        try:
            value=float(row["value"])
        except (ValueError,TypeError,KeyError):
            continue
        if not math.isfinite(value): continue
        field=row.get("field","unknown")
        unit=row.get("unit","")
        mapping=LOINC.get(field)
        code={"text":field.replace("_"," ")}
        # Do not assert a LOINC code without confirmed specimen/method.
        obs={"resourceType":"Observation","status":"preliminary","code":code,
             "valueQuantity":{"value":value,"unit":unit},
             "note":[{"text":"Unverified extraction; human review required."}]}
        if mapping and unit.lower()==mapping[1].lower():
            obs["note"].append({"text":"Candidate LOINC "+mapping[0]+" ("+LOINC_NAMES[mapping[0]]+"); confirm specimen and method."})
        entries.append({"resource":obs})
    return {"resourceType":"Bundle","type":"collection","entry":entries}

def interoperability_report(text, *, approved=False):
    if not approved: raise ValueError("approval_required")
    return {"fhir":export_observations(extract_fields(text),approved=True),
            "coding_candidates":coding_candidates(text),"review_required":True}
