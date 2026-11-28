"""NALAORA-ECG API scaffold.

Educational prototype only; not intended for clinical decisions.
"""
from fastapi import FastAPI

app = FastAPI(
    title="NALAORA-ECG API",
    description=(
        "Experimental ECG heartbeat classification API. "
        "Not for diagnosis, clinical triage, or treatment decisions."
    ),
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Return service status without implying model readiness."""
    return {
        "status": "ok",
        "project": "NALAORA-ECG",
        "model_status": "not_configured",
        "notice": "Research prototype only; not for clinical use.",
    }
