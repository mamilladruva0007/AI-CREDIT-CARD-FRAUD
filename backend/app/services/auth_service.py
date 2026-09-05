from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.security import (
    create_token_pair,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.models.user_profile import UserProfile


class AuthService:

    @staticmethod
    def get_user_by_email(
        db: Session,
        email: str,
    ) -> User | None:

        return (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

    @staticmethod
    def get_user_by_username(
        db: Session,
        username: str,
    ) -> User | None:

        return (
            db.query(User)
            .filter(User.username == username)
            .first()
        )

    @staticmethod
    def get_user_by_phone(
        db: Session,
        phone_number: str,
    ) -> User | None:

        profile = (
            db.query(UserProfile)
            .filter(
                UserProfile.phone_number == phone_number
            )
            .first()
        )

        if profile is None:
            return None

        return (
            db.query(User)
            .filter(User.id == profile.user_id)
            .first()
        )

    @staticmethod
    def register_user(
        db: Session,
        full_name: str,
        email: str,
        username: str,
        phone_number: str,
        password: str,
    ) -> User:

        if AuthService.get_user_by_email(
            db,
            email,
        ):
            raise ValueError(
                "Email already exists."
            )

        if AuthService.get_user_by_username(
            db,
            username,
        ):
            raise ValueError(
                "Username already exists."
            )

        if AuthService.get_user_by_phone(
            db,
            phone_number,
        ):
            raise ValueError(
                "Phone number already exists."
            )

        user = User(
            full_name=full_name,
            email=email,
            username=username,
            hashed_password=hash_password(password),
            is_active=True,
            is_verified=False,
        )

        db.add(user)
        db.flush()

        profile = UserProfile(
            user_id=user.id,
            phone_number=phone_number,
            preferred_currency="INR",
            preferred_language="English",
            risk_level="Low",
            average_transaction_amount=0.0,
            total_transactions=0,
            total_fraud_transactions=0,
            profile_completion=0,
        )

        db.add(profile)

        try:
            db.commit()

        except Exception:
            db.rollback()
            raise

        db.refresh(user)

        return user

    @staticmethod
    def authenticate(
        db: Session,
        identifier: str,
        password: str,
    ) -> User | None:

        user = (
            db.query(User)
            .filter(
                or_(
                    User.username == identifier,
                    User.email == identifier,
                )
            )
            .first()
        )

        if user is None:
            user = AuthService.get_user_by_phone(
                db,
                identifier,
            )

        if user is None:
            return None

        if not user.is_active:
            return None

        if not verify_password(
            password,
            user.hashed_password,
        ):
            return None

        return user

    @staticmethod
    def create_tokens(
        user: User,
    ) -> dict:

        return create_token_pair(user)