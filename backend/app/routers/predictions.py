from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.prediction import PredictionResponse
from app.services.prediction_service import PredictionService


router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
)


@router.get(
    "/",
    response_model=list[PredictionResponse],
)
def get_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return PredictionService.get_predictions(
        db=db,
        current_user=current_user,
    )


@router.get(
    "/statistics",
)
def prediction_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return PredictionService.get_statistics(
        db=db,
        current_user=current_user,
    )


@router.get(
    "/{prediction_id}",
    response_model=PredictionResponse,
)
def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    prediction = PredictionService.get_prediction(
        db=db,
        prediction_id=prediction_id,
        current_user=current_user,
    )

    if prediction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found",
        )

    return prediction


@router.delete(
    "/{prediction_id}",
)
def delete_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = PredictionService.delete_prediction(
        db=db,
        prediction_id=prediction_id,
        current_user=current_user,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found",
        )

    return {
        "message": "Prediction deleted successfully",
    }