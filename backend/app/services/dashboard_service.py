from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.fraud_alert import FraudAlert
from app.models.prediction import Prediction
from app.models.transaction import Transaction
from app.models.user import User


class DashboardService:

    @staticmethod
    def _prediction_value(value):
        if isinstance(value, bool):
            return 1 if value else 0

        if isinstance(value, int):
            return 1 if value == 1 else 0

        if isinstance(value, float):
            return 1 if value == 1 else 0

        try:
            return 1 if int(value) == 1 else 0
        except (ValueError, TypeError):
            value = str(value).strip().lower()

            return 1 if value in (
                "fraud",
                "1",
                "true",
                "yes",
            ) else 0

    @staticmethod
    def _risk_score_value(value):
        if value is None:
            return None

        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _is_fraud_prediction(prediction):
        risk_score = DashboardService._risk_score_value(
            prediction.risk_score
        )

        if risk_score is not None:
            return risk_score >= 70.0

        return (
            DashboardService._prediction_value(
                prediction.prediction
            ) == 1
        )

    @staticmethod
    def get_summary(
        db: Session,
        user: User,
    ):
        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id
            )
            .all()
        )

        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id == user.id
            )
            .all()
        )

        total_transactions = len(predictions)

        fraud_transactions = sum(
            1
            for prediction in predictions
            if DashboardService._is_fraud_prediction(
                prediction
            )
        )

        safe_transactions = (
            total_transactions -
            fraud_transactions
        )

        risk_values = []

        for prediction in predictions:
            risk_score = (
                DashboardService._risk_score_value(
                    prediction.risk_score
                )
            )

            if risk_score is not None:
                risk_values.append(risk_score)

        if risk_values:
            average_risk = (
                sum(risk_values) /
                len(risk_values)
            )
        else:
            average_risk = 0.0

        pending_transactions = sum(
            1
            for transaction in transactions
            if str(
                transaction.status or ""
            ).upper() == "PENDING"
        )

        today_transactions = sum(
            1
            for transaction in transactions
            if (
                transaction.transaction_time
                and transaction.transaction_time.date()
                == date.today()
            )
        )

        alerts = (
            db.query(
                func.count(
                    FraudAlert.alert_id
                )
            )
            .filter(
                FraudAlert.user_id == user.id
            )
            .scalar()
            or 0
        )

        fraud_rate = (
            (
                fraud_transactions /
                total_transactions
            ) * 100
            if total_transactions > 0
            else 0.0
        )

        return {
            "total_transactions": total_transactions,
            "fraud_transactions": fraud_transactions,
            "safe_transactions": safe_transactions,
            "pending_transactions": pending_transactions,
            "today_transactions": today_transactions,
            "average_risk": round(
                average_risk,
                2,
            ),
            "fraud_rate": round(
                fraud_rate,
                2,
            ),
            "alerts": alerts,
        }

    @staticmethod
    def get_status_chart(
        db: Session,
        user: User,
    ):
        rows = (
            db.query(
                Transaction.status,
                func.count(
                    Transaction.transaction_id
                ).label("count"),
            )
            .filter(
                Transaction.user_id == user.id
            )
            .group_by(
                Transaction.status
            )
            .order_by(
                Transaction.status
            )
            .all()
        )

        return [
            {
                "status": status,
                "count": count,
            }
            for status, count in rows
        ]

    @staticmethod
    def get_risk_chart(
        db: Session,
        user: User,
    ):
        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id == user.id
            )
            .all()
        )

        counts = {}

        for prediction in predictions:
            risk_level = (
                str(
                    prediction.risk_level
                    or "UNKNOWN"
                )
                .strip()
                .upper()
            )

            counts[risk_level] = (
                counts.get(risk_level, 0) + 1
            )

        return [
            {
                "risk_level": risk_level,
                "count": count,
            }
            for risk_level, count in counts.items()
        ]

    @staticmethod
    def get_latest_alerts(
        db: Session,
        user: User,
        limit: int = 10,
    ):
        alerts = (
            db.query(FraudAlert)
            .filter(
                FraudAlert.user_id == user.id
            )
            .order_by(
                FraudAlert.created_at.desc()
            )
            .limit(limit)
            .all()
        )

        return [
            {
                "id": alert.alert_id,
                "title": "Fraud Alert",
                "severity": alert.risk_level,
                "risk_score": (
                    float(alert.risk_score)
                    if alert.risk_score is not None
                    else None
                ),
                "resolved": (
                    str(
                        alert.status or ""
                    ).upper() == "RESOLVED"
                ),
                "created_at": alert.created_at,
            }
            for alert in alerts
        ]

    @staticmethod
    def get_recent_transactions(
        db: Session,
        user: User,
        limit: int = 10,
    ):
        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id
            )
            .order_by(
                Transaction.transaction_time.desc()
            )
            .limit(limit)
            .all()
        )

        return [
            {
                "id": transaction.transaction_id,
                "transaction_reference": str(
                    transaction.transaction_id
                ),
                "merchant": transaction.merchant,
                "amount": (
                    float(transaction.amount)
                    if transaction.amount is not None
                    else None
                ),
                "status": transaction.status,
                "is_fraud": bool(
                    transaction.is_fraud
                ),
                "created_at": (
                    transaction.transaction_time
                ),
            }
            for transaction in transactions
        ]

    @staticmethod
    def get_recent_predictions(
        db: Session,
        user: User,
        limit: int = 10,
    ):
        rows = (
            db.query(
                Prediction,
                Transaction,
            )
            .join(
                Transaction,
                Prediction.transaction_id
                == Transaction.transaction_id,
            )
            .filter(
                Prediction.user_id == user.id,
                Transaction.user_id == user.id,
            )
            .order_by(
                Prediction.created_at.desc(),
            )
            .limit(limit)
            .all()
        )

        results = []

        for prediction, transaction in rows:
            prediction_value = (
                DashboardService._prediction_value(
                    prediction.prediction
                )
            )

            risk_score = (
                DashboardService._risk_score_value(
                    prediction.risk_score
                )
            )

            dashboard_fraud = (
                DashboardService._is_fraud_prediction(
                    prediction
                )
            )

            results.append(
                {
                    "id": prediction.prediction_id,
                    "transaction_id": (
                        prediction.transaction_id
                    ),
                    "transaction_reference": str(
                        transaction.transaction_id
                    ),
                    "merchant": transaction.merchant,
                    "amount": (
                        float(transaction.amount)
                        if transaction.amount is not None
                        else None
                    ),
                    "status": transaction.status,
                    "is_fraud": dashboard_fraud,
                    "label": (
                        "Fraud"
                        if dashboard_fraud
                        else "Legitimate"
                    ),
                    "prediction": prediction_value,
                    "fraud_probability": (
                        float(
                            prediction.fraud_probability
                        )
                        if prediction.fraud_probability
                        is not None
                        else None
                    ),
                    "risk_score": risk_score,
                    "risk_level": prediction.risk_level,
                    "model_name": prediction.model_name,
                    "created_at": prediction.created_at,
                }
            )

        return results

    @staticmethod
    def get_dashboard_statistics(
        db: Session,
        user: User,
    ):
        summary = DashboardService.get_summary(
            db,
            user,
        )

        status_chart = (
            DashboardService.get_status_chart(
                db,
                user,
            )
        )

        risk_chart = (
            DashboardService.get_risk_chart(
                db,
                user,
            )
        )

        recent_transactions = (
            DashboardService.get_recent_transactions(
                db,
                user,
                limit=5,
            )
        )

        recent_predictions = (
            DashboardService.get_recent_predictions(
                db,
                user,
                limit=5,
            )
        )

        latest_alerts = (
            DashboardService.get_latest_alerts(
                db,
                user,
                limit=5,
            )
        )

        return {
            "summary": summary,
            "status_chart": status_chart,
            "risk_chart": risk_chart,
            "recent_transactions": (
                recent_transactions
            ),
            "recent_predictions": (
                recent_predictions
            ),
            "latest_alerts": latest_alerts,
        }

    @staticmethod
    def get_system_status():
        return {
            "application": "Online",
            "database": "Connected",
            "prediction_model": "Random Forest",
            "anomaly_model": "River",
            "websocket": "Connected",
            "version": "1.0.0",
        }

    @staticmethod
    def refresh(
        db: Session,
        user: User,
    ):
        return (
            DashboardService.get_dashboard_statistics(
                db,
                user,
            )
        )