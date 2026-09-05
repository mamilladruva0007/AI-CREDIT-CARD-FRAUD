from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.user import User

from app.schemas.profile_schema import (
    ProfileResponse,
    ProfileUpdate,
    ChangePasswordRequest,
    MessageResponse,
    ProfileStatisticsResponse,
    RecentTransactionResponse,
    RecentPredictionResponse,
    ProfileDashboardResponse,
    AccountSummaryResponse,
    ProfileStatusResponse,
    ProfileHealthResponse,
    RefreshProfileResponse,
)

from app.services.profile_service import ProfileService


router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


# ==========================================================
# GET PROFILE
# ==========================================================

@router.get(
    "",
    response_model=ProfileResponse,
)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_profile(
        db=db,
        user=current_user,
    )


# ==========================================================
# UPDATE PROFILE
# ==========================================================

@router.put(
    "",
    response_model=ProfileResponse,
)
def update_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.update_profile(
        db=db,
        user=current_user,
        data=data,
    )


# ==========================================================
# CHANGE PASSWORD
# ==========================================================

@router.put(
    "/change-password",
    response_model=MessageResponse,
)
def change_password(
    data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return ProfileService.change_password(
            db=db,
            user=current_user,
            current_password=data.current_password,
            new_password=data.new_password,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# ==========================================================
# PROFILE STATISTICS
# ==========================================================

@router.get(
    "/statistics",
    response_model=ProfileStatisticsResponse,
)
def get_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_statistics(
        db=db,
        user=current_user,
    )


# ==========================================================
# RECENT TRANSACTIONS
# ==========================================================

@router.get(
    "/recent-transactions",
    response_model=List[RecentTransactionResponse],
)
def recent_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_recent_transactions(
        db=db,
        user=current_user,
    )


# ==========================================================
# RECENT PREDICTIONS
# ==========================================================

@router.get(
    "/recent-predictions",
    response_model=List[RecentPredictionResponse],
)
def recent_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_recent_predictions(
        db=db,
        user=current_user,
    )


# ==========================================================
# PROFILE DASHBOARD
# ==========================================================

@router.get(
    "/dashboard",
    response_model=ProfileDashboardResponse,
)
def profile_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_profile_dashboard(
        db=db,
        user=current_user,
    )


# ==========================================================
# ACCOUNT SUMMARY
# ==========================================================

@router.get(
    "/summary",
    response_model=AccountSummaryResponse,
)
def profile_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.get_account_summary(
        db=db,
        user=current_user,
    )


# ==========================================================
# REFRESH PROFILE
# ==========================================================

@router.get(
    "/refresh",
    response_model=RefreshProfileResponse,
)
def refresh_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ProfileService.refresh_profile(
        db=db,
        user=current_user,
    )


# ==========================================================
# PROFILE HEALTH
# ==========================================================

@router.get(
    "/health",
    response_model=ProfileHealthResponse,
)
def profile_health():
    return {
        "status": "Healthy",
        "module": "Profile",
        "authentication": "Enabled",
        "service": "Running",
    }


# ==========================================================
# PROFILE STATUS
# ==========================================================

@router.get(
    "/status",
    response_model=ProfileStatusResponse,
)
def profile_status(
    current_user: User = Depends(get_current_user),
):
    return {
        "authenticated": True,
        "user_id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "module": "Profile",
        "message": "Profile service is active.",
    }