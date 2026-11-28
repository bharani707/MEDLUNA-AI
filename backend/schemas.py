from pydantic import BaseModel, Field, field_validator
from typing import Literal

class ECGPredictionRequest(BaseModel):
    samples: list[float] = Field(..., min_length=187, max_length=187,
                                 description="One preprocessed 187-sample ECG beat.")
    model: Literal["random_forest"] = "random_forest"

    @field_validator("samples")
    @classmethod
    def finite_samples(cls, values):
        import math
        if not all(math.isfinite(v) for v in values):
            raise ValueError("All ECG samples must be finite numbers.")
        return values

class ECGPredictionResponse(BaseModel):
    predicted_class: str
    probabilities: dict[str, float]
    model: str
    disclaimer: str
