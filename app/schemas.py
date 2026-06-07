"""API response schemas.

Declaring the response shapes with Pydantic gives us automatic request
validation, typed responses, and an auto-generated OpenAPI/Swagger doc
at /docs -- useful evidence of API design for the project report.
"""
from typing import List

from pydantic import BaseModel, Field


class ClassProbability(BaseModel):
    label: str = Field(..., description="Human-readable class name.")
    probability: float = Field(..., ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    description: str
    probabilities: List[ClassProbability]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    app_version: str
