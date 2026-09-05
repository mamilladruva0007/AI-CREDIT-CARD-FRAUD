from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import require_active_user
from app.models.user import User
from app.services.dashboard_service import DashboardService


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_summary(
        db=db,
        user=current_user,
    )


@router.get("/status-chart")
def get_status_chart(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_status_chart(
        db=db,
        user=current_user,
    )


@router.get("/risk-chart")
def get_risk_chart(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_risk_chart(
        db=db,
        user=current_user,
    )


@router.get("/alerts")
def get_latest_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_latest_alerts(
        db=db,
        user=current_user,
    )


@router.get("/transactions")
def get_recent_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_recent_transactions(
        db=db,
        user=current_user,
    )


@router.get("/predictions")
def get_recent_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_recent_predictions(
        db=db,
        user=current_user,
    )


@router.get("/statistics")
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.get_dashboard_statistics(
        db=db,
        user=current_user,
    )


@router.get("/system-status")
def get_system_status():
    return DashboardService.get_system_status()


@router.get("/refresh")
def refresh_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
):
    return DashboardService.refresh(
        db=db,
        user=current_user,
    )