from fastapi import HTTPException, status


def ensure_positive_amount(amount: float) -> None:
    if amount <= 0:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Amount must be positive")
