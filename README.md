# NALAORA-ECG

**Neural Arrhythmia & Localization Analysis for Cardiac Health**

An educational AI/ML prototype for ECG heartbeat classification. It compares engineered signal features with a one-dimensional Convolutional Neural Network (1D-CNN), evaluates class-sensitive performance, and exposes experimental Random Forest predictions through FastAPI.

> **Research prototype only.** This project is not a medical device and is not clinically validated for diagnosis, triage, emergency use, or treatment decisions. Model outputs must not replace review by a qualified healthcare professional.

## Features implemented

- MIT-BIH download and local record-to-beat dataset builder.
- AAMI-style five-group annotation mapping (N, S, V, F, Q).
- Fixed-window beat segmentation and per-beat normalization.
- Twelve statistical/morphology-oriented features.
- Record-grouped Random Forest training and held-out evaluation.
- Optional TensorFlow 1D-CNN training script.
- FastAPI health and experimental prediction endpoints.
- React + Vite dashboard for waveform input and class-score display.
- Pytest checks and GitHub Actions workflow.
- Dockerfile for containerizing the API.

## Architecture

```text
MIT-BIH records (360 Hz)
       |
       v
Annotation mapping + beat segmentation
       |
       +--------------------------+
       |                          |
       v                          v
Waveform normalization       Feature extraction
       |                          |
       v                          v
     1D-CNN                  Random Forest
       |                          |
       +-------------+------------+
                     |
                     v
          Held-out record evaluation
                     |
                     v
             FastAPI inference
                     |
                     v
             React dashboard
```

## Repository layout

```text
backend/                 FastAPI application, schemas and inference
docs/                    Synopsis and methodology
ml/data/                 Dataset download and dataset builder
ml/preprocessing.py      Annotation mapping and beat segmentation
ml/features.py           Engineered feature extraction
ml/train_rf.py           Random Forest training
ml/train_cnn.py          Optional TensorFlow CNN training
frontend/                React + Vite dashboard
tests/                   Automated tests
.github/workflows/       Continuous integration
```

## Setup

### 1. Python environment and API

Python 3.11 is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Download and prepare MIT-BIH

The raw database is downloaded locally and excluded from Git.

```bash
python -m ml.data.download --destination ml/data/raw/mitdb
python -m ml.data.build_dataset --data-dir ml/data/raw/mitdb --output-dir ml/data/processed
```

You can pass an explicit list of record identifiers with `--records 100 101 103`. The builder uses lead 0 by default; inspect the record metadata and choose a consistent lead for your experiment.

### 3. Train the Random Forest

```bash
python -m ml.train_rf --dataset ml/data/processed/mitbih_beats.npz
```

This creates `ml/saved_models/random_forest.joblib` and a metrics JSON file. The split is grouped by record, so beats from one record do not appear in both partitions.

### 4. Optional 1D-CNN

Install the optional TensorFlow dependency set first. TensorFlow may require a compatible Python/platform setup and is substantially larger to install.

```bash
pip install -r requirements-cnn.txt
python -m ml.train_cnn --dataset ml/data/processed/mitbih_beats.npz --epochs 30
```

### 5. Start the API

```bash
uvicorn backend.main:app --reload
```

- Health: `http://localhost:8000/health`
- Interactive API docs: `http://localhost:8000/docs`
- Prediction: `POST /predict` with a JSON body containing exactly 187 finite numeric samples.

The prediction endpoint returns HTTP 503 until the Random Forest artifact has been trained and saved.

### 6. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

By default, the frontend calls `http://localhost:8000`. To use another API host, create `frontend/.env` with `VITE_API_URL=https://your-api-host` and restart Vite. Do not put secrets in frontend environment variables.

## Dataset and scientific notes

The initial benchmark is the [MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/1.0.0/). MIT-BIH recordings are sampled at 360 Hz. The builder extracts a 187-sample window (90 samples before and 97 after each annotation) at the original sampling rate; it does not resample the signal. This is a project-specific window, not a claim that 187 samples is the database's native beat format.

The annotation grouping is explicitly implemented in `ml/preprocessing.py`. Verify it against the convention and task requirements you cite in your academic report. Dataset selection, record split, lead choice, and annotation mapping can change results.

The Random Forest evaluation uses a group-aware holdout. For rigorous research, predefine a fixed record split and use grouped cross-validation for hyperparameter selection. The current CNN script uses a record-disjoint holdout but its validation subset is drawn from the training records; review and lock down a fixed experiment protocol before reporting final results.

## API example

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"samples":[0.0, 0.01, ... exactly 187 numeric values ...]}'
```

## Development status

- [x] Initial documentation and project structure
- [x] MIT-BIH data download and beat builder
- [x] Preprocessing and feature extraction
- [x] Random Forest training/evaluation script
- [x] Optional 1D-CNN training script
- [x] FastAPI health and prediction endpoints
- [x] React dashboard
- [x] Basic automated tests and CI workflow
- [ ] Execute tests and training in a local environment
- [ ] Review annotation mapping and freeze record split
- [ ] Add actual measured results and error analysis
- [ ] Deploy API and frontend and verify live integration

## Responsible use

- No patient-facing diagnosis, triage, or treatment recommendations.
- Do not claim clinical validation or real-time clinical readiness.
- Do not fabricate performance metrics.
- Never upload patient-identifiable data or secrets to this public repository.
- Use only authorized datasets and follow PhysioNet's applicable terms.

## License

No license has been selected yet. Standard copyright applies until a license is added.
