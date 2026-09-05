from sqlalchemy.orm import Session

from app.models.user import User
from app.models.transaction import Transaction
from app.models.prediction import Prediction
from app.models.fraud_alert import FraudAlert

from app.services.fraud_service import fraud_service


class PredictionService:

    @staticmethod
    def predict_transaction(
        db: Session,
        transaction: Transaction,
    ) -> Prediction:

        result = fraud_service.predict(transaction)

        transaction.is_fraud = (
            result["prediction"] == 1
        )

        transaction.status = (
            "BLOCKED"
            if result["prediction"] == 1
            else "APPROVED"
        )

        db.commit()
        db.refresh(transaction)

        prediction = (
            db.query(Prediction)
            .filter(
                Prediction.transaction_id
                == transaction.transaction_id
            )
            .first()
        )

        # ==================================================
        # SHAP EXPLANATION
        # ==================================================
        # FraudService.predict() returns the SHAP summary dict
        # under both "shap_summary" and "shap_explanation" keys.
        # The prediction model persists this in the JSON column
        # shap_explanation so that the API can surface it.
        shap_explanation = (
            result.get("shap_explanation")
        )

        if shap_explanation is None:
            shap_explanation = (
                result.get("shap_summary")
            )

        if isinstance(
            shap_explanation,
            str,
        ):
            shap_explanation = {
                "available": True,
                "summary": shap_explanation,
            }

        if prediction is not None:

            prediction.prediction = (
                result["prediction"]
            )

            prediction.fraud_probability = (
                result["fraud_probability"]
            )

            prediction.risk_score = (
                result["risk_score"]
            )

            prediction.anomaly_score = (
                result["anomaly_score"]
            )

            prediction.risk_level = (
                result["risk_level"]
            )

            prediction.model_name = (
                result.get(
                    "model_name",
                    "Random Forest + River",
                )
            )

            prediction.shap_explanation = (
                shap_explanation
            )

        else:

            prediction = Prediction(
                transaction_id=(
                    transaction.transaction_id
                ),
                user_id=transaction.user_id,
                prediction=result["prediction"],
                fraud_probability=(
                    result["fraud_probability"]
                ),
                risk_score=(
                    result["risk_score"]
                ),
                anomaly_score=(
                    result["anomaly_score"]
                ),
                risk_level=(
                    result["risk_level"]
                ),
                model_name=result.get(
                    "model_name",
                    "Random Forest + River",
                ),
                shap_explanation=(
                    shap_explanation
                ),
            )

            db.add(prediction)

        db.commit()
        db.refresh(prediction)


        if prediction.prediction == 1:

            existing_alert = (
                db.query(FraudAlert)
                .filter(
                    FraudAlert.transaction_id
                    == transaction.transaction_id
                )
                .first()
            )

            if existing_alert is None:

                if prediction.risk_score >= 80:

                    risk_level = "HIGH"

                elif prediction.risk_score >= 50:

                    risk_level = "MEDIUM"

                else:

                    risk_level = "LOW"

                alert = FraudAlert(
                    transaction_id=(
                        transaction.transaction_id
                    ),
                    user_id=transaction.user_id,
                    fraud_probability=(
                        prediction.fraud_probability
                    ),
                    anomaly_score=(
                        prediction.anomaly_score
                    ),
                    risk_score=(
                        prediction.risk_score
                    ),
                    risk_level=risk_level,
                    reason=(
                        f"Transaction "
                        f"{transaction.transaction_id} "
                        f"has been flagged as "
                        f"{prediction.prediction} "
                        f"with a risk score of "
                        f"{prediction.risk_score:.2f}%."
                    ),
                    status="OPEN",
                )

                db.add(alert)

                db.commit()

                db.refresh(alert)

        return prediction

    @staticmethod
    def _compute_confidence(
        prediction: Prediction,
    ) -> float | None:

        if prediction.fraud_probability is not None:

            probability = float(
                prediction.fraud_probability
            )

            return round(
                max(
                    probability,
                    1 - probability,
                )
                * 100,
                2,
            )

        return None

    @staticmethod
    def _normalize_prediction(
        raw_prediction,
    ) -> int:

        if isinstance(
            raw_prediction,
            bool,
        ):

            return int(raw_prediction)

        if isinstance(
            raw_prediction,
            int,
        ):

            return raw_prediction

        try:

            return int(raw_prediction)

        except (
            ValueError,
            TypeError,
        ):

            normalized = str(
                raw_prediction
            ).strip().lower()

            if normalized in (
                "fraud",
                "1",
                "true",
            ):

                return 1

            return 0

    @staticmethod
    def _to_response(
        prediction: Prediction,
        merchant: str = None,
        amount: str = None,
    ) -> dict:

        prediction_int = (
            PredictionService._normalize_prediction(
                prediction.prediction
            )
        )

        label = (
            "Fraud"
            if prediction_int == 1
            else "Legitimate"
        )

        return {
            "id": prediction.prediction_id,

            "transaction_id": (
                prediction.transaction_id
            ),

            "user_id": prediction.user_id,

            "prediction": prediction_int,

            "label": label,

            "fraud_probability": (
                float(
                    prediction.fraud_probability
                )
                if prediction.fraud_probability
                is not None
                else None
            ),

            "confidence_score": (
                PredictionService._compute_confidence(
                    prediction
                )
            ),

            "anomaly_score": (
                float(
                    prediction.anomaly_score
                )
                if prediction.anomaly_score
                is not None
                else None
            ),

            "risk_score": (
                float(
                    prediction.risk_score
                )
                if prediction.risk_score
                is not None
                else None
            ),

            "risk_level": (
                prediction.risk_level
            ),

            "shap_summary": (
                prediction.shap_explanation
            ),

            "model_name": (
                prediction.model_name
            ),

            "merchant": merchant,

            "amount": (
                float(amount)
                if amount is not None
                else None
            ),

            "created_at": (
                prediction.created_at
            ),
        }

    @staticmethod
    def get_predictions(
        db: Session,
        current_user: User,
    ):

        rows = (
            db.query(
                Prediction,
                Transaction.merchant,
                Transaction.amount,
            )
            .join(
                Transaction,
                Prediction.transaction_id
                == Transaction.transaction_id,
            )
            .filter(
                Prediction.user_id
                == current_user.id
            )
            .order_by(
                Prediction.created_at.desc()
            )
            .all()
        )

        results = []

        for (
            prediction,
            merchant,
            amount,
        ) in rows:

            results.append(
                PredictionService._to_response(
                    prediction=prediction,
                    merchant=merchant,
                    amount=amount,
                )
            )

        return results

    @staticmethod
    def get_prediction(
        db: Session,
        prediction_id: int,
        current_user: User,
    ):

        rows = (
            db.query(
                Prediction,
                Transaction.merchant,
                Transaction.amount,
            )
            .join(
                Transaction,
                Prediction.transaction_id
                == Transaction.transaction_id,
            )
            .filter(
                Prediction.prediction_id
                == prediction_id,
                Prediction.user_id
                == current_user.id,
            )
            .first()
        )

        if rows is None:

            return None

        prediction, merchant, amount = rows

        return (
            PredictionService._to_response(
                prediction=prediction,
                merchant=merchant,
                amount=amount,
            )
        )

    @staticmethod
    def delete_prediction(
        db: Session,
        prediction_id: int,
        current_user: User,
    ) -> bool:

        prediction = (
            db.query(Prediction)
            .filter(
                Prediction.prediction_id
                == prediction_id,
                Prediction.user_id
                == current_user.id,
            )
            .first()
        )

        if prediction is None:

            return False

        db.delete(prediction)

        db.commit()

        return True

    @staticmethod
    def get_statistics(
        db: Session,
        current_user: User,
    ):

        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id
                == current_user.id
            )
            .all()
        )

        total = len(predictions)

        fraud = 0
        legitimate = 0

        critical = 0
        high = 0
        medium = 0
        low = 0

        for prediction in predictions:

            prediction_int = (
                PredictionService._normalize_prediction(
                    prediction.prediction
                )
            )

            if prediction_int == 1:

                fraud += 1

            else:

                legitimate += 1

            risk_level = (
                str(
                    prediction.risk_level
                ).strip().upper()
                if prediction.risk_level
                else ""
            )

            if risk_level == "CRITICAL":

                critical += 1

            elif risk_level == "HIGH":

                high += 1

            elif risk_level == "MEDIUM":

                medium += 1

            elif risk_level == "LOW":

                low += 1

        return {
            "total_predictions": total,
            "fraud_predictions": fraud,
            "legitimate_predictions": legitimate,
            "critical_risk": critical,
            "high_risk": high,
            "medium_risk": medium,
            "low_risk": low,
        }


prediction_service = PredictionService()