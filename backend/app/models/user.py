from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimeStampMixin


class User(TimeStampMixin, Base):

    __tablename__ = "users"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    # ==========================================================
    # USER INFORMATION
    # ==========================================================

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    username: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # ==========================================================
    # ACCOUNT STATUS
    # ==========================================================

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # ==========================================================
    # USER PROFILE
    # ==========================================================

    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # ==========================================================
    # TRANSACTIONS
    # ==========================================================

    transactions = relationship(
        "Transaction",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # PREDICTIONS
    # ==========================================================

    predictions = relationship(
        "Prediction",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # FRAUD ALERTS
    # ==========================================================

    fraud_alerts = relationship(
        "FraudAlert",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # NOTIFICATION LOGS
    # ==========================================================

    notification_logs = relationship(
        "NotificationLog",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # AUTH VERIFICATIONS
    # ==========================================================

    verifications = relationship(
        "AuthVerification",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # LOGIN HISTORY
    # ==========================================================

    login_history = relationship(
        "LoginHistory",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # DEVICES
    # ==========================================================

    devices = relationship(
        "CustomerDevice",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:
        return (
            f"<User("
            f"id={self.id}, "
            f"username='{self.username}', "
            f"email='{self.email}'"
            f")>"
        )