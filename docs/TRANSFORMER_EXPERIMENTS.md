# Transformer experiments

The default pipeline remains lightweight. Optional biomedical NER uses a local fine-tuned d4data/biomedical-ner-all checkpoint with SafeTensors and no remote code. The actual CPU smoke test succeeded in GitHub Actions run 46150981336, extracting metformin and the numeric dosage span 500 from synthetic text. The unit was not included. Scores are uncalibrated.

## Reproduce
Install requirements-transformers.txt, run python scripts/download_ner.py, then:
```sh
python -m scripts.benchmark_ner --model models/biomedical-ner --dataset evaluation/ner_synthetic.json
python scripts/compare_transformers.py
```

The NER reference set has only three synthetic sentences and five annotated spans. It is a smoke benchmark, not representative evaluation. Exact span precision, recall and F1 are reported; annotation conventions may differ from the model's training data.

BioBERT, ClinicalBERT and LayoutLMv3 experiments measure finite feature tensors, dimensions, parameter counts and elapsed time including loading. They are not fine-tuned NER or document extraction models. LayoutLMv3 uses synthetic word boxes, not real scanned pages; its license restricts commercial use. Review each model license before reuse. Comparison execution and new benchmark results must be verified in CI before reporting success.

Only synthetic or approved de-identified inputs are permitted. No clinical validation or patient-care use. No paid API is required.

## Verified results (2026-11-28)

Comparison run 46151120188 succeeded: BioBERT 108310272 parameters, 8.245 s; ClinicalBERT 108310272 parameters, 5.161 s; LayoutLMv3 125326976 parameters, 5.335 s. Times include loading and are not isolated inference latency. All feature tensors passed finite-value checks.

NER run 46151212284 succeeded: precision 1.0, recall 0.8, F1 0.888888888888889, 5 gold spans, 4 predictions, 4 true positives. Three synthetic sentences only. No clinical accuracy claim. The three base model experiments do not constitute comparative task-specific NER accuracy or full visual layout extraction. Broader benchmarking remains necessary.

CI emitted a Node.js action runtime deprecation warning, not a test failure.
