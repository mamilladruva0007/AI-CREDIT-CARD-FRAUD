from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    UserResponse,
)
from app.services.auth_service import AuthService
from app.services.notification_service import NotificationService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        user = AuthService.register_user(
            db=db,
            full_name=request.full_name,
            email=request.email,
            username=request.username,
            phone_number=request.phone_number,
            password=request.password,
        )

        NotificationService.send_registration_notifications(
            full_name=user.full_name,
            email=user.email,
            phone_number=request.phone_number,
        )

        return RegisterResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            username=user.username,
            phone_number=request.phone_number,
            is_active=user.is_active,
            is_verified=user.is_verified,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.post(
    "/login",
    response_model=LoginResponse,
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    user = AuthService.authenticate(
        db=db,
        identifier=request.identifier,
        password=request.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username, email, phone number, or password.",
        )

    tokens = AuthService.create_tokens(user)

    phone_number = None

    if user.profile:
        phone_number = user.profile.phone_number

    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        user=UserResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            username=user.username,
            phone_number=phone_number,
            is_active=user.is_active,
            is_verified=user.is_verified,
        ),
    )