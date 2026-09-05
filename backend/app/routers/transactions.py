from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.transaction_schema import TransactionCreate
from app.services.fraud_service import (
    fraud_service,
    persist_prediction,
)
from app.services.transaction_service import TransactionService
from app.services.websocket_service import manager


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


# ==========================================================
# BUILD TRANSACTION RESPONSE
# ==========================================================

def build_transaction_response(
    transaction,
    full_name=None,
):
    return {
        "transaction_id": transaction.transaction_id,

        "user_id": transaction.user_id,

        "full_name": full_name,

        "cc_num": transaction.cc_num,

        "merchant": transaction.merchant,

        "category": transaction.category,

        "amount": (
            float(transaction.amount)
            if transaction.amount is not None
            else None
        ),

        "city": transaction.city,

        "state": transaction.state,

        "zip": transaction.zip,

        "lat": (
            float(transaction.lat)
            if transaction.lat is not None
            else None
        ),

        "longitude": (
            float(transaction.longitude)
            if transaction.longitude is not None
            else None
        ),

        "device_identifier": (
            transaction.device_identifier
        ),

        "device_type": (
            transaction.device_type
        ),

        "transaction_source": (
            transaction.transaction_source
        ),

        "transaction_time": (
            transaction.transaction_time
        ),

        "is_fraud": (
            transaction.is_fraud
        ),

        "fraud_probability": (
            float(transaction.fraud_probability)
            if transaction.fraud_probability is not None
            else None
        ),

        "anomaly_score": (
            float(transaction.anomaly_score)
            if transaction.anomaly_score is not None
            else None
        ),

        "risk_score": (
            float(transaction.risk_score)
            if transaction.risk_score is not None
            else None
        ),

        "risk_level": (
            transaction.risk_level
        ),

        "status": (
            transaction.status
        ),

        "created_at": (
            transaction.created_at
        ),
    }


# ==========================================================
# BUILD PREDICTION PAYLOAD
# ==========================================================

def build_prediction_payload(
    transaction,
    prediction_data,
):
    return {
        "transaction_id": (
            transaction.transaction_id
        ),

        "prediction": (
            prediction_data["label"]
        ),

        "fraud_probability": (
            prediction_data["fraud_probability"]
        ),

        "anomaly_score": (
            prediction_data["anomaly_score"]
        ),

        "risk_score": (
            prediction_data["risk_score"]
        ),

        "confidence_score": (
            prediction_data["confidence_score"]
        ),

        "risk_level": (
            prediction_data["risk_level"]
        ),

        "shap_summary": (
            prediction_data["shap_summary"]
        ),

        "model_name": (
            prediction_data["model_name"]
        ),

        "processing_time_ms": (
            prediction_data["processing_time_ms"]
        ),
    }


# ==========================================================
# ANALYZE TRANSACTION
# ==========================================================

def analyze_transaction(
    db: Session,
    transaction,
):
    prediction_data = fraud_service.predict(
        transaction
    )

    prediction_data["transaction_id"] = (
        transaction.transaction_id
    )

    prediction = persist_prediction(
        db=db,
        transaction=transaction,
        prediction_data=build_prediction_payload(
            transaction,
            prediction_data,
        ),
    )

    return prediction_data, prediction


# ==========================================================
# BROADCAST TRANSACTION
# ==========================================================

async def broadcast_transaction(
    event: str,
    transaction,
    prediction,
):
    await manager.broadcast(
        event=event,
        data={
            "transaction_id": (
                transaction.transaction_id
            ),

            "prediction_id": (
                prediction.prediction_id
            ),

            "prediction": (
                prediction.prediction
            ),

            "fraud_probability": (
                prediction.fraud_probability
            ),

            "anomaly_score": (
                prediction.anomaly_score
            ),

            "risk_score": (
                prediction.risk_score
            ),

            "confidence_score": getattr(
                prediction,
                "confidence_score",
                None,
            ),

            "risk_level": (
                prediction.risk_level
            ),

            "status": (
                transaction.status
            ),

            "is_fraud": (
                transaction.is_fraud
            ),
        },
    )


# ==========================================================
# CREATE TRANSACTION
# ==========================================================

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
async def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:

        transaction = (
            TransactionService.create_transaction(
                db=db,
                payload=payload,
                user=current_user,
            )
        )

        prediction_data, prediction = (
            analyze_transaction(
                db=db,
                transaction=transaction,
            )
        )

        await broadcast_transaction(
            event="transaction.created",
            transaction=transaction,
            prediction=prediction,
        )

        return {
            "message": (
                "Transaction created and "
                "analyzed successfully."
            ),

            "transaction_id": (
                transaction.transaction_id
            ),

            "transaction": (
                build_transaction_response(
                    transaction,
                    current_user.full_name,
                )
            ),

            "prediction": {
                "prediction_id": (
                    prediction.prediction_id
                ),

                "prediction": (
                    prediction.prediction
                ),

                "fraud_probability": (
                    float(
                        prediction.fraud_probability
                    )
                    if prediction.fraud_probability
                    is not None
                    else None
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

                "confidence_score": (
                    prediction_data.get(
                        "confidence_score"
                    )
                ),

                "model_name": (
                    prediction.model_name
                ),
            },
        }

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        )


# ==========================================================
# CREATE FRAUD TEST TRANSACTION
# ==========================================================

@router.post(
    "/create-fraud",
)
async def create_fraud_transaction(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    payload = TransactionCreate(
        cc_num="4111111111111111",
        merchant="Amazon",
        category="Shopping",
        amount=99999.00,
        city="Hyderabad",
        state="Telangana",
        zip="500001",
        lat=17.385,
        longitude=78.4867,
        device_type="Mobile",
        transaction_source="Manual",
    )

    try:

        transaction = (
            TransactionService.create_transaction(
                db=db,
                payload=payload,
                user=current_user,
            )
        )

        prediction_data, prediction = (
            analyze_transaction(
                db=db,
                transaction=transaction,
            )
        )

        await broadcast_transaction(
            event="transaction.created",
            transaction=transaction,
            prediction=prediction,
        )

        return {
            "message": (
                "Fraud test transaction "
                "created successfully."
            ),

            "transaction_id": (
                transaction.transaction_id
            ),

            "prediction_id": (
                prediction.prediction_id
            ),

            "prediction": (
                prediction_data
            ),
        }

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        )


# ==========================================================
# CREATE GENUINE TEST TRANSACTION
# ==========================================================

@router.post(
    "/create-genuine",
)
async def create_genuine_transaction(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    payload = TransactionCreate(
        cc_num="4111111111111111",
        merchant="DMart",
        category="Groceries",
        amount=850.00,
        city="Hyderabad",
        state="Telangana",
        zip="500081",
        lat=17.4435,
        longitude=78.3772,
        device_type="Mobile",
        transaction_source="Mobile App",
    )

    try:

        transaction = (
            TransactionService.create_transaction(
                db=db,
                payload=payload,
                user=current_user,
            )
        )

        prediction_data, prediction = (
            analyze_transaction(
                db=db,
                transaction=transaction,
            )
        )

        await broadcast_transaction(
            event="transaction.created",
            transaction=transaction,
            prediction=prediction,
        )

        return {
            "message": (
                "Genuine test transaction "
                "created successfully."
            ),

            "transaction_id": (
                transaction.transaction_id
            ),

            "prediction_id": (
                prediction.prediction_id
            ),

            "prediction": (
                prediction_data
            ),
        }

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        )


# ==========================================================
# PREDICT EXISTING TRANSACTION
# ==========================================================

@router.post(
    "/{transaction_id}/predict",
)
async def predict_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = (
        TransactionService.get_transaction(
            db=db,
            transaction_id=transaction_id,
            user=current_user,
        )
    )

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found.",
        )

    transaction = result["transaction"]

    full_name = result["full_name"]

    try:

        prediction_data, prediction = (
            analyze_transaction(
                db=db,
                transaction=transaction,
            )
        )

        await broadcast_transaction(
            event="transaction.prediction",
            transaction=transaction,
            prediction=prediction,
        )

        return {
            "message":
                "Prediction completed successfully.",

            "transaction":
                build_transaction_response(
                    transaction,
                    full_name,
                ),

            "prediction": {
                "prediction_id":
                    prediction.prediction_id,

                "prediction":
                    prediction.prediction,

                "fraud_probability": (
                    float(
                        prediction.fraud_probability
                    )
                    if prediction.fraud_probability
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

                "risk_level":
                    prediction.risk_level,

                "anomaly_score": (
                    float(
                        prediction.anomaly_score
                    )
                    if prediction.anomaly_score
                    is not None
                    else None
                ),

                "confidence_score":
                    prediction_data.get(
                        "confidence_score"
                    ),

                "model_name":
                    prediction.model_name,
            },
        }

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        )


# ==========================================================
# GET ALL TRANSACTIONS
# ==========================================================

@router.get(
    "/",
)
def get_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = (
        TransactionService.get_all_transactions(
            db=db,
            user=current_user,
        )
    )

    transactions = []

    for item in results:

        transaction = item["transaction"]

        full_name = item["full_name"]

        transactions.append(
            build_transaction_response(
                transaction,
                full_name,
            )
        )

    return transactions


# ==========================================================
# TRANSACTION SUMMARY
# ==========================================================

@router.get(
    "/summary/stats",
)
def transaction_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = (
        TransactionService.get_all_transactions(
            db=db,
            user=current_user,
        )
    )

    total_transactions = len(results)

    fraud_transactions = 0

    total_amount = 0.0

    for item in results:

        transaction = item["transaction"]

        if transaction.is_fraud:
            fraud_transactions += 1

        if transaction.amount is not None:

            total_amount += float(
                transaction.amount
            )

    safe_transactions = (
        total_transactions -
        fraud_transactions
    )

    return {
        "total_transactions":
            total_transactions,

        "fraud_transactions":
            fraud_transactions,

        "safe_transactions":
            safe_transactions,

        "total_amount":
            total_amount,
    }


# ==========================================================
# GET TRANSACTION BY ID
# ==========================================================

@router.get(
    "/{transaction_id}",
)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = (
        TransactionService.get_transaction(
            db=db,
            transaction_id=transaction_id,
            user=current_user,
        )
    )

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found.",
        )

    transaction = result["transaction"]

    full_name = result["full_name"]

    return build_transaction_response(
        transaction,
        full_name,
    )


# ==========================================================
# DELETE TRANSACTION
# ==========================================================

@router.delete(
    "/{transaction_id}",
)
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = (
        TransactionService.delete_transaction(
            db=db,
            transaction_id=transaction_id,
            user=current_user,
        )
    )

    if not deleted:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found.",
        )

    return {
        "message":
            "Transaction deleted successfully."
    }