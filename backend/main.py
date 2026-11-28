"""NALAORA-ECG experimental inference API."""
from pathlib import Path
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.schemas import ECGPredictionRequest, ECGPredictionResponse
from backend.service import predict_random_forest, DISCLAIMER

app = FastAPI(
    title="NALAORA-ECG API",
    description="Experimental ECG heartbeat classification. Not for clinical decisions.",
    version="0.2.1",
)

# Local Vite development origins. Configure a restricted origin list for deployment.
allowed_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
def health() -> dict[str, str]:
    ready = (Path(os.getenv("MODEL_DIR", "ml/saved_models")) / "random_forest.joblib").exists()
    return {
        "status": "ok",
        "project": "NALAORA-ECG",
        "model_status": "ready" if ready else "not_configured",
        "notice": DISCLAIMER,
    }

@app.post("/predict", response_model=ECGPredictionResponse)
def predict(request: ECGPredictionRequest):
    try:
        return predict_random_forest(request.samples)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        # Avoid returning internal paths or exception details to API clients.
        raise HTTPException(status_code=500, detail="Inference failed; check server logs.") from exc
