from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    DECIMAL,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.user import User


class Transaction(Base):

    __tablename__ = "transactions"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    transaction_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    # ==========================================================
    # USER OWNERSHIP
    # ==========================================================

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # ==========================================================
    # CARD INFORMATION
    # ==========================================================

    cc_num: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    # ==========================================================
    # TRANSACTION INFORMATION
    # ==========================================================

    merchant: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    amount: Mapped[Decimal] = mapped_column(
        DECIMAL(12, 2),
        nullable=False,
    )

    city: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    state: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    zip: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )

    lat: Mapped[Decimal | None] = mapped_column(
        DECIMAL(10, 6),
        nullable=True,
    )

    longitude: Mapped[Decimal | None] = mapped_column(
        DECIMAL(10, 6),
        nullable=True,
    )

    # ==========================================================
    # DEVICE INFORMATION
    # ==========================================================

    device_identifier: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    device_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    transaction_source: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    # ==========================================================
    # TRANSACTION TIME
    # ==========================================================

    transaction_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        index=True,
    )

    # ==========================================================
    # FRAUD DETECTION
    # ==========================================================

    is_fraud: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    fraud_probability: Mapped[Decimal | None] = mapped_column(
        DECIMAL(8, 6),
        nullable=True,
    )

    anomaly_score: Mapped[Decimal | None] = mapped_column(
        DECIMAL(8, 6),
        nullable=True,
    )

    risk_score: Mapped[Decimal | None] = mapped_column(
        DECIMAL(8, 4),
        nullable=True,
    )

    risk_level: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="APPROVED",
        nullable=False,
    )

    # ==========================================================
    # CREATED TIME
    # ==========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user: Mapped[User] = relationship(
        "User",
        back_populates="transactions",
    )

    # ==========================================================
    # NOTIFICATION LOGS
    # ==========================================================

    notification_logs = relationship(
        "NotificationLog",
        back_populates="transaction",
    )

    # ==========================================================
    # TRANSACTION BEHAVIOR
    # ==========================================================

    behavior = relationship(
        "TransactionBehavior",
        back_populates="transaction",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # ==========================================================
    # PREDICTION
    # ==========================================================

    prediction = relationship(
        "Prediction",
        back_populates="transaction",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # FRAUD ALERTS
    # ==========================================================

    fraud_alerts = relationship(
        "FraudAlert",
        back_populates="transaction",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:

        return (
            f"<Transaction("
            f"transaction_id={self.transaction_id}, "
            f"user_id={self.user_id}, "
            f"merchant='{self.merchant}', "
            f"amount={self.amount}, "
            f"status='{self.status}', "
            f"fraud={self.is_fraud}"
            f")>"
        )