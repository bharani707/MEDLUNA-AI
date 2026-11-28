import pytest
from medluna.interoperability import interoperability_report, coding_candidates, export_observations
from medluna.rcm import review_claim

def test_fhir():
    r=interoperability_report("[Page 2]\nHemoglobin: 12 g/dL",approved=True)
    o=r["fhir"]["entry"][0]["resource"]
    assert o["status"]=="preliminary" and o["valueQuantity"]["value"]==12
    assert "718-7" in str(o["note"]) and "coding" not in o["code"]

def test_inferred_unit():
    assert not interoperability_report("Hemoglobin: 12",approved=True)["fhir"]["entry"]

def test_coding():
    assert coding_candidates("[Page 2]\nDiagnosis: Essential hypertension")[0]["code"]=="I10"
    assert not coding_candidates("Diagnosis: No essential hypertension\nMetformin 500 mg")

def test_approval():
    with pytest.raises(ValueError): export_observations({})
    with pytest.raises(ValueError): review_claim({})

def test_claim():
    r={"claim_id":"synthetic-1","patient_id":"synthetic-p","provider_id":"synthetic-provider","service_date":"2026-11-28","currency":"INR","total":"0.30","items":[{"amount":"0.10"},{"amount":"0.20"}]}
    assert review_claim(r,approved=True)["status"]=="basic_checks_passed"
    r["total"]="0.31"
    assert "total_mismatch" in review_claim(r,approved=True)["issues"]

def test_bad_claim():
    r=review_claim({"total":"NaN","items":[{"amount":"1"}]},approved=True)
    assert "invalid_amount" in r["issues"] and "patient_id" in r["missing_fields"]


@pytest.mark.parametrize("label,code",[("Asthma, unspecified","J45.9"),("Nonallergic asthma","J45.1"),("Emphysema, unspecified","J43.9")])
def test_expanded_icd(label,code):
    assert coding_candidates("Diagnosis: "+label)[0]["code"]==code
    assert not coding_candidates("Diagnosis: Possible "+label)

@pytest.mark.parametrize("field,unit,code",[("hba1c","%","4548-4"),("hdl_cholesterol","mg/dL","2085-9"),("triglycerides","mg/dL","2571-8")])
def test_expanded_loinc(field,unit,code):
    row={"field":field,"unit":unit,"value":"12","unit_inferred":False}
    assert code in str(export_observations({"lab_observations":[row]},approved=True))
    row["unit"]="unknown"
    assert code not in str(export_observations({"lab_observations":[row]},approved=True))
