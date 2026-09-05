from fastapi import Depends, HTTPException, status

from app.middleware.auth import get_current_user
from app.models.user import User


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    return current_user


def require_analyst_or_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role.lower() not in ["admin", "analyst"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    return current_user