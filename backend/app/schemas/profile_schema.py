
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class ProfileResponse(BaseModel):
    id: int
    username: str   
    email: EmailStr
    full_name: Optional[str] = None
    role: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ProfileUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class ProfileStatisticsResponse(BaseModel):
    total_transactions: int
    fraud_transactions: int
    safe_transactions: int
    total_predictions: int
    fraud_alerts: int
    average_risk: float


class AccountSummaryResponse(BaseModel):
    username: str
    email: EmailStr
    member_since: datetime
    total_transactions: int
    fraud_transactions: int
    safe_transactions: int
    total_predictions: int
    fraud_alerts: int
    average_risk: float


class RecentTransactionResponse(BaseModel):
    id: int
    transaction_reference: str
    merchant: str
    amount: float
    status: str
    is_fraud: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class RecentPredictionResponse(BaseModel):
    id: int
    transaction_id: int
    prediction: int
    label: str
    fraud_probability: float
    risk_score: float
    anomaly_score: float
    risk_level: str
    model_name: str
    merchant: str
    amount: float
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ProfileDashboardResponse(BaseModel):
    profile: ProfileResponse
    statistics: ProfileStatisticsResponse
    recent_transactions: List[RecentTransactionResponse]
    recent_predictions: List[RecentPredictionResponse]


class ProfileStatusResponse(BaseModel):
    authenticated: bool
    user_id: int
    username: str
    email: EmailStr
    module: str
    message: str


class ProfileHealthResponse(BaseModel):
    status: str
    module: str
    authentication: str
    service: str


class MessageResponse(BaseModel):
    message: str


class RefreshProfileResponse(ProfileDashboardResponse):
    pass
