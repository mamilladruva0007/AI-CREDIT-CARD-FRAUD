from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.report_schema import ReportSummaryResponse
from app.services.report_service import ReportService


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


# ==========================================================
# Reports Dashboard Summary
# ==========================================================

@router.get(
    "/summary",
    response_model=ReportSummaryResponse,
)
def report_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return ReportService.get_summary(
        db=db,
        user=current_user,
    )


# ==========================================================
# Export Transactions
# ==========================================================

@router.get("/transactions")
def download_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    csv_data = ReportService.export_transactions(
        db=db,
        user=current_user,
    )

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=transactions.csv"
        },
    )


# ==========================================================
# Export Predictions
# ==========================================================

@router.get("/predictions")
def download_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    csv_data = ReportService.export_predictions(
        db=db,
        user=current_user,
    )

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=predictions.csv"
        },
    )


# ==========================================================
# Export Fraud Alerts
# ==========================================================

@router.get("/alerts")
def download_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    csv_data = ReportService.export_alerts(
        db=db,
        user=current_user,
    )

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=fraud_alerts.csv"
        },
    )