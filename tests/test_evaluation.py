from scripts.evaluate_baseline import evaluate_cases, precision_recall_f1


def test_exact_match_metrics():
    metrics = precision_recall_f1({("a", "x")}, {("a", "x"), ("a", "y")})
    assert metrics["true_positive"] == 1
    assert metrics["false_positive"] == 1
    assert metrics["false_negative"] == 0
    assert metrics["precision"] == 0.5
    assert metrics["recall"] == 1.0


def test_synthetic_evaluation_returns_separate_metric_groups():
    cases = [{
        "id": "synthetic-1",
        "text": "Laboratory report\nHemoglobin: 12.5 g/dL",
        "expected_category": "laboratory_report",
        "expected_lab_observations": [{"field": "hemoglobin", "value": "12.5"}],
        "expected_medications": [],
    }]
    result = evaluate_cases(cases)
    assert result["document_count"] == 1
    assert result["document_type_accuracy"] == 1.0
    assert result["lab_observation_exact_match"]["f1"] == 1.0
    assert "not clinical validation" in result["warning"]



def test_checked_in_synthetic_corpus_smoke_metrics():
    import json
    from pathlib import Path
    dataset = json.loads(Path("evaluation/synthetic_cases.json").read_text(encoding="utf-8"))
    result = evaluate_cases(dataset)
    assert result["document_count"] == 3
    assert result["document_type_accuracy"] == 1.0
    assert result["lab_observation_exact_match"]["f1"] == 1.0
    assert result["medication_name_exact_match"]["f1"] == 1.0
