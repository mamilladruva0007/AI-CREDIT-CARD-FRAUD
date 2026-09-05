from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.fraud_schema import (
    FraudPredictionOut,
    FraudPredictionRequest,
)
from app.schemas.transaction_schema import TransactionCreate
from app.services.fraud_service import (
    persist_prediction,
    predict_payload,
)
from app.services.transaction_service import (
    create_transaction,
)
from app.services.websocket_service import manager


router = APIRouter(
    prefix="/fraud",
    tags=["Fraud"],
)


@router.post(
    "/predict",
    response_model=FraudPredictionOut,
)
async def predict(
    payload: FraudPredictionRequest,
    persist: bool = True,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        prediction_data = predict_payload(
            payload
        )

        if not persist:
            return prediction_data

        transaction_payload = TransactionCreate(
            card_holder_name="Fraud Detection User",

            card_number=(
                payload.cc_num
                if payload.cc_num
                else "0000000000000000"
            ),

            cc_num=(
                payload.cc_num
                if payload.cc_num
                else "0000000000000000"
            ),

            merchant=payload.merchant_name,

            category=payload.merchant_category,

            transaction_type=payload.transaction_type,

            amount=payload.amount,

            currency="INR",

            city=payload.city,

            state=payload.state,

            country=payload.country,

            zip=(
                payload.zip
                if payload.zip
                else "000000"
            ),

            lat=(
                payload.lat
                if payload.lat is not None
                else 0.0
            ),

            long=(
                payload.long
                if payload.long is not None
                else 0.0
            ),

            device_type=payload.device_type,

            ip_address=payload.ip_address,

            transaction_source=payload.transaction_source,

            gender=(
                payload.gender
                if payload.gender
                else "Unknown"
            ),

            job=(
                payload.job
                if payload.job
                else "Unknown"
            ),

            city_pop=(
                payload.city_pop
                if payload.city_pop is not None
                else 0
            ),

            customer_age=(
                payload.customer_age
                if payload.customer_age is not None
                else 30
            ),
        )

        transaction = create_transaction(
            db=db,
            payload=transaction_payload,
            user=user,
        )

        prediction = persist_prediction(
            db=db,
            transaction=transaction,
            prediction_data=prediction_data,
        )

        prediction_data["transaction_id"] = (
            transaction.id
        )

        await manager.broadcast(
            event="fraud.prediction",
            data={
                "transaction_id": transaction.id,
                "prediction_id": prediction.id,
                **prediction_data,
            },
        )

        return prediction_data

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