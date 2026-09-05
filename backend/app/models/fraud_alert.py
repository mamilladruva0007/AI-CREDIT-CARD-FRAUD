from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    DateTime,
    DECIMAL,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class FraudAlert(Base):

    __tablename__ = "fraud_alerts"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    alert_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    # ==========================================================
    # TRANSACTION
    # ==========================================================

    transaction_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "transactions.transaction_id",
            ondelete="CASCADE",
        ),
        nullable=False,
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
    # FRAUD SCORES
    # ==========================================================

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

    # ==========================================================
    # RISK INFORMATION
    # ==========================================================

    risk_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="OPEN",
        nullable=False,
        index=True,
    )

    # ==========================================================
    # RESOLUTION
    # ==========================================================

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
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
    # TRANSACTION RELATIONSHIP
    # ==========================================================

    transaction = relationship(
        "Transaction",
        back_populates="fraud_alerts",
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user = relationship(
        "User",
        back_populates="fraud_alerts",
    )

    # ==========================================================
    # NOTIFICATION RELATIONSHIP
    # ==========================================================

    notification_logs = relationship(
        "NotificationLog",
        back_populates="fraud_alert",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:

        return (
            f"<FraudAlert("
            f"alert_id={self.alert_id}, "
            f"transaction_id={self.transaction_id}, "
            f"user_id={self.user_id}, "
            f"risk_level='{self.risk_level}', "
            f"status='{self.status}'"
            f")>"
        )