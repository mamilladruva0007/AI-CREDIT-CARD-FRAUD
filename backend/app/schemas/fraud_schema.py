from pydantic import BaseModel, ConfigDict, Field


class FraudPredictionRequest(BaseModel):

    transaction_id: int | None = None

    amount: float = Field(
        ...,
        gt=0,
    )

    merchant_name: str

    merchant_category: str

    transaction_type: str

    city: str

    state: str

    country: str

    device_type: str

    ip_address: str

    transaction_source: str

    cc_num: str | None = None

    zip: str | None = None

    lat: float | None = None

    long: float | None = None

    gender: str | None = None

    job: str | None = None

    city_pop: int | None = None

    customer_age: int | None = None


class FraudPredictionOut(BaseModel):

    transaction_id: int | None = None

    prediction: str

    fraud_probability: float

    anomaly_score: float

    risk_score: float

    confidence_score: float

    risk_level: str

    shap_summary: str | None = None

    model_name: str

    processing_time_ms: int

    random_forest_probability: float | None = None

    random_forest_percentage: float | None = None

    anomaly_percentage: float | None = None

    final_risk_percentage: float | None = None

    random_forest_weight: float | None = None

    anomaly_weight: float | None = None

    model_config = ConfigDict(
        from_attributes=True,
    )


FraudPredictionResponse = FraudPredictionOut