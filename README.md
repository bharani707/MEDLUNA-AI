# NALAORA-ECG

**Neural Arrhythmia & Localization Analysis for Cardiac Health**

An educational AI/ML prototype for ECG heartbeat classification. It is intended to compare engineered signal features with a one-dimensional Convolutional Neural Network (1D-CNN), evaluate class-sensitive performance, and expose experimental predictions through a FastAPI service.

> **Research prototype only.** This project is not a medical device and is not clinically validated for diagnosis, triage, emergency use, or treatment decisions. Model outputs must not replace review by a qualified healthcare professional.

## Objectives

- Build a reproducible ECG preprocessing pipeline.
- Compare a feature-based Random Forest baseline with a waveform-based 1D-CNN.
- Address class imbalance and prevent record-level data leakage.
- Evaluate with per-class precision, recall, F1, macro F1, confusion matrices, and suitable ROC-AUC analysis.
- Provide a validated API for experimental model outputs.

## Proposed architecture

```text
MIT-BIH ECG records
       |
       v
Record-level data split
       |
       +---------------------+
       |                     |
       v                     v
Waveform preprocessing   Feature extraction
       |                     |
       v                     v
     1D-CNN              Random Forest
       |                     |
       +----------+----------+
                  |
                  v
           Evaluation
                  |
                  v
            FastAPI API
                  |
                  v
       Review-oriented dashboard
```

## Repository structure

- `backend/` — FastAPI service
- `docs/` — academic synopsis and methodology
- `ml/` — data, preprocessing, features, training, evaluation
- `tests/` — automated tests

## Dataset

The initial benchmark is the [MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/1.0.0/). Review its documentation and PhysioNet terms before use. Do not commit raw ECG records or private clinical data to this public repository.

MIT-BIH recordings are sampled at 360 Hz. Any fixed 187-sample beat representation requires a documented segmentation and resampling procedure; it is not the database's native sampling format. The mapping of annotation symbols to AAMI classes (N, S, V, F, Q) must be explicitly documented.

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

The API is currently a scaffold. Model training and inference will be added after the data pipeline is implemented and tested.

## Development checklist

- [x] Project scope and safety boundaries
- [ ] Dataset acquisition and annotation mapping
- [ ] Record-level train/validation/test split
- [ ] Preprocessing and feature extraction
- [ ] Random Forest baseline
- [ ] 1D-CNN training
- [ ] Held-out evaluation
- [ ] Model-backed API
- [ ] Frontend, tests and deployment

## Responsible use

- No patient-facing diagnosis, triage, or treatment recommendations.
- Do not claim clinical validation or real-time clinical readiness.
- Do not fabricate performance metrics.
- Never upload patient-identifiable data or secrets to this repository.

## License

No license has been selected yet. Standard copyright applies until a license is added.
