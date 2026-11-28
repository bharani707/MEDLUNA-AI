from medluna.rag import answer

def encoder(rows):
    return [[1,0] if "hemoglobin" in r.lower() else [0,1] for r in rows]

def test_approval():
    assert answer("hemoglobin 12", "hemoglobin")["status"]=="approval_required"

def test_grounded():
    r=answer("[Page 3]\nhemoglobin 12 g/dL","hemoglobin",approved=True,encoder=encoder,generator=lambda _: "12 g/dL")
    assert r["answer"]=="12 g/dL" and r["sources"][0]["page"]==3

def test_hallucination():
    r=answer("hemoglobin 12","hemoglobin",approved=True,encoder=encoder,generator=lambda _: "99")
    assert r["answer"] is None

def test_no_match():
    assert answer("hemoglobin 12","address",approved=True,encoder=encoder)["status"]=="insufficient_evidence"
