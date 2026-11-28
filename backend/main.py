"""NALAORA-ECG experimental inference API."""
from fastapi import FastAPI, HTTPException
from backend.schemas import ECGPredictionRequest, ECGPredictionResponse
from backend.service import predict_random_forest, DISCLAIMER

app = FastAPI(
    title="NALAORA-ECG API",
    description="Experimental ECG heartbeat classification. Not for clinical decisions.",
    version="0.2.0",
)

@app.get("/health")
def health() -> dict[str, str]:
    from pathlib import Path
    import os
    ready = (Path(os.getenv("MODEL_DIR", "ml/saved_models")) / "random_forest.joblib").exists()
    return {"status": "ok", "project": "NALAORA-ECG",
            "model_status": "ready" if ready else "not_configured",
            "notice": DISCLAIMER}

@app.post("/predict", response_model=ECGPredictionResponse)
def predict(request: ECGPredictionRequest):
    try:
        return predict_random_forest(request.samples)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Inference failed; check server logs.") from exc
