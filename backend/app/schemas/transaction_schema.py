from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# ==========================================================
# CREATE TRANSACTION
# ==========================================================


class TransactionCreate(BaseModel):

    # ======================================================
    # CARD INFORMATION
    # ======================================================

    cc_num: str = Field(
        ...,
        min_length=12,
        max_length=19,
    )

    # ======================================================
    # MERCHANT INFORMATION
    # ======================================================

    merchant: str = Field(
        ...,
        min_length=1,
        max_length=255,
    )

    category: str | None = Field(
        default=None,
        max_length=100,
    )

    # ======================================================
    # TRANSACTION INFORMATION
    # ======================================================

    amount: float = Field(
        ...,
        gt=0,
    )

    transaction_time: datetime = Field(
        default_factory=datetime.utcnow,
    )

    # ======================================================
    # LOCATION
    # ======================================================

    city: str | None = Field(
        default=None,
        max_length=100,
    )

    state: str | None = Field(
        default=None,
        max_length=100,
    )

    zip: str | None = Field(
        default=None,
        max_length=10,
    )

    lat: float | None = None

    longitude: float | None = None

    # ======================================================
    # DEVICE INFORMATION
    # ======================================================

    device_identifier: str | None = Field(
        default=None,
        max_length=255,
    )

    device_type: str | None = Field(
        default=None,
        max_length=50,
    )

    transaction_source: str | None = Field(
        default=None,
        max_length=50,
    )


# ==========================================================
# TRANSACTION RESPONSE
# ==========================================================


class TransactionResponse(BaseModel):

    # ======================================================
    # TRANSACTION IDENTIFICATION
    # ======================================================

    transaction_id: int

    # ======================================================
    # USER OWNERSHIP
    # ======================================================

    user_id: int

    # ======================================================
    # CARD INFORMATION
    # ======================================================

    cc_num: str

    # ======================================================
    # MERCHANT INFORMATION
    # ======================================================

    merchant: str

    category: str | None

    # ======================================================
    # TRANSACTION INFORMATION
    # ======================================================

    amount: float

    transaction_time: datetime

    # ======================================================
    # LOCATION
    # ======================================================

    city: str | None

    state: str | None

    zip: str | None

    lat: float | None

    longitude: float | None

    # ======================================================
    # DEVICE INFORMATION
    # ======================================================

    device_identifier: str | None

    device_type: str | None

    transaction_source: str | None

    # ======================================================
    # FRAUD DETECTION
    # ======================================================

    is_fraud: bool

    fraud_probability: float | None

    anomaly_score: float | None

    risk_score: float | None

    risk_level: str | None

    status: str

    # ======================================================
    # TIMESTAMP
    # ======================================================

    created_at: datetime

    # ======================================================
    # ORM SUPPORT
    # ======================================================

    model_config = ConfigDict(
        from_attributes=True,
    )