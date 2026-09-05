from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.transaction_schema import TransactionCreate


class TransactionService:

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
        if prediction is None:
            return False

        risk_score = (
            TransactionService._risk_score_value(
                prediction.risk_score
            )
        )

        if risk_score is not None:
            return risk_score >= 70.0

        return (
            TransactionService._prediction_value(
                prediction.prediction
            ) == 1
        )

    @staticmethod
    def _apply_prediction_to_transaction(
        transaction,
        prediction,
    ):
        if prediction is None:
            return transaction

        risk_score = (
            TransactionService._risk_score_value(
                prediction.risk_score
            )
        )

        fraud_probability = (
            TransactionService._risk_score_value(
                prediction.fraud_probability
            )
        )

        anomaly_score = (
            TransactionService._risk_score_value(
                prediction.anomaly_score
            )
        )

        is_fraud = (
            TransactionService._is_fraud_prediction(
                prediction
            )
        )

        transaction.is_fraud = is_fraud

        transaction.fraud_probability = (
            fraud_probability
        )

        transaction.anomaly_score = (
            anomaly_score
        )

        transaction.risk_score = (
            risk_score
        )

        transaction.risk_level = (
            prediction.risk_level
        )

        return transaction

    @staticmethod
    def create_transaction(
        db: Session,
        payload: TransactionCreate,
        user: User,
    ) -> Transaction:

        transaction = Transaction(
            user_id=user.id,

            cc_num=payload.cc_num,

            merchant=payload.merchant,
            category=payload.category,
            amount=payload.amount,

            city=payload.city,
            state=payload.state,
            zip=payload.zip,
            lat=payload.lat,
            longitude=payload.longitude,

            device_identifier=(
                payload.device_identifier
            ),

            device_type=payload.device_type,

            transaction_source=(
                payload.transaction_source
            ),

            transaction_time=(
                payload.transaction_time
            ),

            is_fraud=False,

            fraud_probability=None,

            anomaly_score=None,

            risk_score=None,

            risk_level=None,

            status="APPROVED",
        )

        try:
            db.add(transaction)

            db.commit()

            db.refresh(transaction)

        except Exception:
            db.rollback()
            raise

        return transaction

    @staticmethod
    def get_transaction(
        db: Session,
        transaction_id: int,
        user: User,
    ):

        result = (
            db.query(
                Transaction,
                User.full_name,
                Prediction,
            )
            .join(
                User,
                Transaction.user_id == User.id,
            )
            .outerjoin(
                Prediction,
                Prediction.transaction_id
                == Transaction.transaction_id,
            )
            .filter(
                Transaction.transaction_id
                == transaction_id,

                Transaction.user_id
                == user.id,
            )
            .order_by(
                Prediction.created_at.desc()
            )
            .first()
        )

        if result is None:
            return None

        transaction, full_name, prediction = result

        TransactionService._apply_prediction_to_transaction(
            transaction,
            prediction,
        )

        return {
            "transaction": transaction,
            "full_name": full_name,
        }

    @staticmethod
    def get_all_transactions(
        db: Session,
        user: User,
    ):

        results = (
            db.query(
                Transaction,
                User.full_name,
                Prediction,
            )
            .join(
                User,
                Transaction.user_id == User.id,
            )
            .outerjoin(
                Prediction,
                Prediction.transaction_id
                == Transaction.transaction_id,
            )
            .filter(
                Transaction.user_id == user.id,
            )
            .order_by(
                Transaction.created_at.desc(),
                Prediction.created_at.desc(),
            )
            .all()
        )

        transactions = []

        processed_transaction_ids = set()

        for (
            transaction,
            full_name,
            prediction,
        ) in results:

            transaction_id = (
                transaction.transaction_id
            )

            if transaction_id in processed_transaction_ids:
                continue

            processed_transaction_ids.add(
                transaction_id
            )

            TransactionService._apply_prediction_to_transaction(
                transaction,
                prediction,
            )

            transactions.append(
                {
                    "transaction": transaction,
                    "full_name": full_name,
                }
            )

        return transactions

    @staticmethod
    def delete_transaction(
        db: Session,
        transaction_id: int,
        user: User,
    ) -> bool:

        transaction = (
            db.query(Transaction)
            .filter(
                Transaction.transaction_id
                == transaction_id,

                Transaction.user_id
                == user.id,
            )
            .first()
        )

        if transaction is None:
            return False

        try:
            db.delete(transaction)

            db.commit()

        except Exception:
            db.rollback()
            raise

        return True


def create_transaction(
    db: Session,
    payload: TransactionCreate,
    user: User,
) -> Transaction:

    return TransactionService.create_transaction(
        db=db,
        payload=payload,
        user=user,
    )


def get_transaction(
    db: Session,
    transaction_id: int,
    user: User,
):

    return TransactionService.get_transaction(
        db=db,
        transaction_id=transaction_id,
        user=user,
    )


def get_all_transactions(
    db: Session,
    user: User,
):

    return TransactionService.get_all_transactions(
        db=db,
        user=user,
    )


def delete_transaction(
    db: Session,
    transaction_id: int,
    user: User,
) -> bool:

    return TransactionService.delete_transaction(
        db=db,
        transaction_id=transaction_id,
        user=user,
    )