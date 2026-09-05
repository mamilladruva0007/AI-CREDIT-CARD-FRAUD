from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class PredictionResponse(BaseModel):
    id: int

    transaction_id: int

    user_id: int

    prediction: int

    label: str

    fraud_probability: float

    risk_score: float

    anomaly_score: float

    risk_level: str

    # SHAP explanation is a structured JSON object produced by
    # shap.TreeExplainer (see FraudService.calculate_shap_summary).
    # Legacy rows may still hold plain strings, so both are accepted.
    shap_summary: dict[str, Any] | str | None = None

    model_name: str

    confidence_score: float | None = None

    merchant: str | None = None

    amount: float | None = None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class PredictionStatistics(BaseModel):
    total_predictions: int

    fraud_predictions: int

    legitimate_predictions: int

    critical_risk: int

    high_risk: int

    medium_risk: int

    low_risk: int


class PredictionDeleteResponse(BaseModel):
    message: str