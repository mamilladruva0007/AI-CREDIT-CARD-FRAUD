from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class PredictionCreate(BaseModel):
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
    model_name: str = "Random Forest + River"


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
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
