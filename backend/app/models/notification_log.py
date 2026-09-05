from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class NotificationLog(Base):

    __tablename__ = "notification_logs"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    notification_id: Mapped[int] = mapped_column(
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
    # TRANSACTION
    # ==========================================================

    transaction_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "transactions.transaction_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ==========================================================
    # FRAUD ALERT
    # ==========================================================

    alert_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "fraud_alerts.alert_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ==========================================================
    # NOTIFICATION INFORMATION
    # ==========================================================

    notification_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    notification_event: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    recipient: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    subject: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ==========================================================
    # DELIVERY STATUS
    # ==========================================================

    status: Mapped[str] = mapped_column(
        String(20),
        default="PENDING",
        nullable=False,
    )

    provider_message_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # ==========================================================
    # CREATED TIME
    # ==========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user = relationship(
        "User",
        back_populates="notification_logs",
    )

    # ==========================================================
    # TRANSACTION RELATIONSHIP
    # ==========================================================

    transaction = relationship(
        "Transaction",
        back_populates="notification_logs",
    )

    # ==========================================================
    # FRAUD ALERT RELATIONSHIP
    # ==========================================================

    fraud_alert = relationship(
        "FraudAlert",
        back_populates="notification_logs",
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:
        return (
            f"<NotificationLog("
            f"id={self.notification_id}, "
            f"user_id={self.user_id}, "
            f"type='{self.notification_type}', "
            f"status='{self.status}'"
            f")>"
        )