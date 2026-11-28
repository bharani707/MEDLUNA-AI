from medluna.transformer_ner import extract_entities

def test_unconfigured():
    assert extract_entities("Synthetic report")["status"] == "model_not_configured"

def test_offsets():
    def fake_engine(chunk):
        start = chunk.find("metformin")
        return [] if start < 0 else [{"start": start, "end": start+9,
            "entity_group": "MEDICATION", "score": 0.9}]
    text = "Synthetic report\nmetformin 500 mg"
    result = extract_entities(text, engine=fake_engine)
    entity = result["entities"][0]
    assert text[entity["start"]:entity["end"]] == "metformin"
    assert entity["review_required"]

def test_failure():
    def broken(chunk):
        raise RuntimeError("test")
    assert extract_entities("test", engine=broken)["status"] == "model_unavailable"
