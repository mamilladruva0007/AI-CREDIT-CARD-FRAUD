from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.fraud_alert import FraudAlert
from app.models.user import User


router = APIRouter(
    prefix="/alerts",
    tags=["Fraud Alerts"],
)


def alert_to_dict(alert: FraudAlert) -> dict:
    return {
        "id": alert.alert_id,
        "alert_id": alert.alert_id,
        "transaction_id": alert.transaction_id,
        "user_id": alert.user_id,
        "fraud_probability": (
            float(alert.fraud_probability)
            if alert.fraud_probability is not None
            else None
        ),
        "anomaly_score": (
            float(alert.anomaly_score)
            if alert.anomaly_score is not None
            else None
        ),
        "risk_score": (
            float(alert.risk_score)
            if alert.risk_score is not None
            else None
        ),
        "risk_level": alert.risk_level,
        "reason": alert.reason,
        "status": alert.status,
        "resolved_at": alert.resolved_at,
        "created_at": alert.created_at,
    }


@router.get("/")
def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alerts = (
        db.query(FraudAlert)
        .filter(
            FraudAlert.user_id == current_user.id
        )
        .order_by(
            FraudAlert.created_at.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        alert_to_dict(alert)
        for alert in alerts
    ]


@router.get("/{alert_id}")
def get_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = (
        db.query(FraudAlert)
        .filter(
            FraudAlert.alert_id == alert_id,
            FraudAlert.user_id == current_user.id,
        )
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found.",
        )

    return alert_to_dict(alert)


@router.patch("/{alert_id}/resolve")
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = (
        db.query(FraudAlert)
        .filter(
            FraudAlert.alert_id == alert_id,
            FraudAlert.user_id == current_user.id,
        )
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found.",
        )

    if alert.status == "RESOLVED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alert already resolved.",
        )

    alert.status = "RESOLVED"
    alert.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert resolved successfully.",
        "alert": alert_to_dict(alert),
    }


@router.get("/unresolved/count")
def unresolved_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    count = (
        db.query(FraudAlert)
        .filter(
            FraudAlert.user_id == current_user.id,
            FraudAlert.status != "RESOLVED",
        )
        .count()
    )

    return {
        "unresolved_alerts": count,
    }