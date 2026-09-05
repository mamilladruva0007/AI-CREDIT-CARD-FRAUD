from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password

from app.models.fraud_alert import FraudAlert
from app.models.prediction import Prediction
from app.models.transaction import Transaction
from app.models.user import User


class ProfileService:

    # ==========================================================
    # INTERNAL HELPERS
    # ==========================================================

    @staticmethod
    def _normalize_prediction(value) -> int:
        if isinstance(value, bool):
            return int(value)

        if isinstance(value, int):
            return value

        if isinstance(value, str):
            value = value.strip().lower()

            if value in ("fraud", "1", "true"):
                return 1

            if value in ("legitimate", "genuine", "safe", "0", "false"):
                return 0

        try:
            return int(value)
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _prediction_label(value) -> str:
        prediction = ProfileService._normalize_prediction(value)

        return "Fraud" if prediction == 1 else "Legitimate"

    # ==========================================================
    # GET PROFILE
    # ==========================================================

    @staticmethod
    def get_profile(
        db: Session,
        user: User,
    ):
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": getattr(
                user,
                "full_name",
                user.username,
            ),
            "role": getattr(
                user,
                "role",
                "User",
            ),
            "created_at": user.created_at,
        }

    # ==========================================================
    # UPDATE PROFILE
    # ==========================================================

    @staticmethod
    def update_profile(
        db: Session,
        user: User,
        data,
    ):
        if hasattr(data, "username") and data.username:
            user.username = data.username

        if hasattr(data, "email") and data.email:
            user.email = data.email

        if hasattr(data, "full_name"):
            user.full_name = data.full_name

        db.commit()
        db.refresh(user)

        return ProfileService.get_profile(
            db=db,
            user=user,
        )

    # ==========================================================
    # CHANGE PASSWORD
    # ==========================================================

    @staticmethod
    def change_password(
        db: Session,
        user: User,
        current_password: str,
        new_password: str,
    ):
        if not verify_password(
            current_password,
            user.hashed_password,
        ):
            raise ValueError(
                "Current password is incorrect."
            )

        user.hashed_password = hash_password(
            new_password
        )

        db.commit()
        db.refresh(user)

        return {
            "message": "Password updated successfully."
        }

    # ==========================================================
    # PROFILE STATISTICS
    # ==========================================================

    @staticmethod
    def get_statistics(
        db: Session,
        user: User,
    ):
        total_transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id
            )
            .count()
        )

        fraud_transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id,
                Transaction.is_fraud.is_(True),
            )
            .count()
        )

        safe_transactions = (
            total_transactions
            - fraud_transactions
        )

        total_predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id == user.id
            )
            .count()
        )

        fraud_alerts = (
            db.query(FraudAlert)
            .filter(
                FraudAlert.user_id == user.id
            )
            .count()
        )

        average_risk = (
            db.query(
                func.avg(
                    Prediction.risk_score
                )
            )
            .filter(
                Prediction.user_id == user.id
            )
            .scalar()
        )

        if average_risk is None:
            average_risk = 0

        return {
            "total_transactions": total_transactions,
            "fraud_transactions": fraud_transactions,
            "safe_transactions": safe_transactions,
            "total_predictions": total_predictions,
            "fraud_alerts": fraud_alerts,
            "average_risk": round(
                float(average_risk),
                2,
            ),
        }

    # ==========================================================
    # RECENT TRANSACTIONS
    # ==========================================================

    @staticmethod
    def get_recent_transactions(
        db: Session,
        user: User,
        limit: int = 5,
    ):
        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id
            )
            .order_by(
                Transaction.created_at.desc()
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
                "amount": float(
                    transaction.amount
                )
                if transaction.amount is not None
                else None,
                "status": transaction.status,
                "is_fraud": bool(
                    transaction.is_fraud
                ),
                "created_at": transaction.created_at,
            }
            for transaction in transactions
        ]

    # ==========================================================
    # RECENT PREDICTIONS
    # ==========================================================

    @staticmethod
    def get_recent_predictions(
        db: Session,
        user: User,
        limit: int = 5,
    ):
        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id == user.id
            )
            .order_by(
                Prediction.created_at.desc()
            )
            .limit(limit)
            .all()
        )

        results = []

        for prediction in predictions:
            prediction_value = (
                ProfileService._normalize_prediction(
                    prediction.prediction
                )
            )

            label = (
                ProfileService._prediction_label(
                    prediction.prediction
                )
            )

            transaction = prediction.transaction

            results.append(
                {
                    "id": prediction.prediction_id,
                    "transaction_id": prediction.transaction_id,
                    "prediction": prediction_value,
                    "label": label,
                    "fraud_probability": (
                        float(
                            prediction.fraud_probability
                        )
                        if prediction.fraud_probability is not None
                        else None
                    ),
                    "risk_score": (
                        float(
                            prediction.risk_score
                        )
                        if prediction.risk_score is not None
                        else None
                    ),
                    "risk_level": prediction.risk_level,
                    "anomaly_score": (
                        float(
                            prediction.anomaly_score
                        )
                        if prediction.anomaly_score is not None
                        else None
                    ),
                    "model_name": prediction.model_name,
                    "created_at": prediction.created_at,
                    "merchant": (
                        transaction.merchant
                        if transaction is not None
                        else None
                    ),
                    "amount": (
                        float(transaction.amount)
                        if transaction is not None
                        and transaction.amount is not None
                        else None
                    ),
                }
            )

        return results

    # ==========================================================
    # PROFILE DASHBOARD
    # ==========================================================

    @staticmethod
    def get_profile_dashboard(
        db: Session,
        user: User,
    ):
        return {
            "profile": ProfileService.get_profile(
                db=db,
                user=user,
            ),
            "statistics": ProfileService.get_statistics(
                db=db,
                user=user,
            ),
            "recent_transactions": (
                ProfileService.get_recent_transactions(
                    db=db,
                    user=user,
                )
            ),
            "recent_predictions": (
                ProfileService.get_recent_predictions(
                    db=db,
                    user=user,
                )
            ),
        }

    # ==========================================================
    # REFRESH PROFILE
    # ==========================================================

    @staticmethod
    def refresh_profile(
        db: Session,
        user: User,
    ):
        return ProfileService.get_profile_dashboard(
            db=db,
            user=user,
        )

    # ==========================================================
    # ACCOUNT SUMMARY
    # ==========================================================

    @staticmethod
    def get_account_summary(
        db: Session,
        user: User,
    ):
        statistics = ProfileService.get_statistics(
            db=db,
            user=user,
        )

        return {
            "username": user.username,
            "email": user.email,
            "member_since": user.created_at,
            "total_transactions": (
                statistics["total_transactions"]
            ),
            "fraud_transactions": (
                statistics["fraud_transactions"]
            ),
            "safe_transactions": (
                statistics["safe_transactions"]
            ),
            "total_predictions": (
                statistics["total_predictions"]
            ),
            "fraud_alerts": (
                statistics["fraud_alerts"]
            ),
            "average_risk": (
                statistics["average_risk"]
            ),
        }

    # ==========================================================
    # PROFILE EXISTS
    # ==========================================================

    @staticmethod
    def profile_exists(
        user: User,
    ) -> bool:
        return user is not None


profile_service = ProfileService()