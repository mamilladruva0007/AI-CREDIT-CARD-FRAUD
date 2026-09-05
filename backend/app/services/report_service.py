import csv
import io
import json
from typing import Any

from sqlalchemy.orm import Session

from app.models.fraud_alert import FraudAlert
from app.models.prediction import Prediction
from app.models.transaction import Transaction
from app.models.user import User


class ReportService:

    @staticmethod
    def get_summary(
        db: Session,
        user: User,
    ) -> dict[str, Any]:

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

        alerts = (
            db.query(FraudAlert)
            .filter(
                FraudAlert.user_id == user.id
            )
            .all()
        )

        total_transactions = len(transactions)

        fraud_cases = sum(
            1
            for transaction in transactions
            if transaction.is_fraud
        )

        safe_transactions = (
            total_transactions - fraud_cases
        )

        transaction_reports = len(transactions)
        prediction_reports = len(predictions)
        fraud_alert_reports = len(alerts)

        reports = (
            transaction_reports
            + prediction_reports
            + fraud_alert_reports
        )

        return {
            "transactions": total_transactions,
            "fraud_cases": fraud_cases,
            "safe_transactions": safe_transactions,
            "reports": reports,
            "transaction_reports": transaction_reports,
            "prediction_reports": prediction_reports,
            "fraud_alert_reports": fraud_alert_reports,
        }

    @staticmethod
    def export_transactions(
        db: Session,
        user: User,
    ) -> str:

        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user.id
            )
            .order_by(
                Transaction.created_at.desc()
            )
            .all()
        )

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(
            [
                "Transaction ID",
                "User ID",
                "Card Number",
                "Merchant",
                "Category",
                "Amount",
                "City",
                "State",
                "ZIP",
                "Latitude",
                "Longitude",
                "Device Identifier",
                "Device Type",
                "Transaction Source",
                "Transaction Time",
                "Status",
                "Is Fraud",
                "Fraud Probability",
                "Anomaly Score",
                "Risk Score",
                "Risk Level",
                "Created At",
            ]
        )

        for transaction in transactions:

            writer.writerow(
                [
                    transaction.transaction_id,
                    transaction.user_id,
                    transaction.cc_num,
                    transaction.merchant,
                    transaction.category,
                    transaction.amount,
                    transaction.city,
                    transaction.state,
                    transaction.zip,
                    transaction.lat,
                    transaction.longitude,
                    transaction.device_identifier,
                    transaction.device_type,
                    transaction.transaction_source,
                    transaction.transaction_time,
                    transaction.status,
                    transaction.is_fraud,
                    transaction.fraud_probability,
                    transaction.anomaly_score,
                    transaction.risk_score,
                    transaction.risk_level,
                    transaction.created_at,
                ]
            )

        return output.getvalue()

    @staticmethod
    def export_predictions(
        db: Session,
        user: User,
    ) -> str:

        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.user_id == user.id
            )
            .order_by(
                Prediction.created_at.desc()
            )
            .all()
        )

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(
            [
                "Prediction ID",
                "Transaction ID",
                "User ID",
                "Prediction",
                "Fraud Probability",
                "Confidence Score",
                "Anomaly Score",
                "Risk Score",
                "Risk Level",
                "Model Name",
                "Model Version",
                "SHAP Explanation",
                "Created At",
            ]
        )

        for prediction in predictions:

            shap_explanation = (
                json.dumps(
                    prediction.shap_explanation
                )
                if prediction.shap_explanation is not None
                else ""
            )

            writer.writerow(
                [
                    prediction.prediction_id,
                    prediction.transaction_id,
                    prediction.user_id,
                    prediction.prediction,
                    prediction.fraud_probability,
                    prediction.confidence_score,
                    prediction.anomaly_score,
                    prediction.risk_score,
                    prediction.risk_level,
                    prediction.model_name,
                    prediction.model_version,
                    shap_explanation,
                    prediction.created_at,
                ]
            )

        return output.getvalue()

    @staticmethod
    def export_alerts(
        db: Session,
        user: User,
    ) -> str:

        alerts = (
            db.query(FraudAlert)
            .filter(
                FraudAlert.user_id == user.id
            )
            .order_by(
                FraudAlert.created_at.desc()
            )
            .all()
        )

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(
            [
                "Alert ID",
                "Transaction ID",
                "User ID",
                "Fraud Probability",
                "Anomaly Score",
                "Risk Score",
                "Risk Level",
                "Reason",
                "Status",
                "Resolved At",
                "Created At",
            ]
        )

        for alert in alerts:

            writer.writerow(
                [
                    alert.alert_id,
                    alert.transaction_id,
                    alert.user_id,
                    alert.fraud_probability,
                    alert.anomaly_score,
                    alert.risk_score,
                    alert.risk_level,
                    alert.reason,
                    alert.status,
                    alert.resolved_at,
                    alert.created_at,
                ]
            )

        return output.getvalue()


report_service = ReportService()