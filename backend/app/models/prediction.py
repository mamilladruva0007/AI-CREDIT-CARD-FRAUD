from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    DateTime,
    DECIMAL,
    ForeignKey,
    Integer,
    JSON,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Prediction(Base):

    __tablename__ = "predictions"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    prediction_id: Mapped[int] = mapped_column(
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
    # PREDICTION
    # ==========================================================

    prediction: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # ==========================================================
    # FRAUD SCORES
    # ==========================================================

    fraud_probability: Mapped[Decimal | None] = mapped_column(
        DECIMAL(8, 6),
        nullable=True,
    )

    confidence_score: Mapped[Decimal | None] = mapped_column(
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
    # RISK LEVEL
    # ==========================================================

    risk_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="LOW",
    )

    # ==========================================================
    # MODEL INFORMATION
    # ==========================================================

    model_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    model_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    shap_explanation: Mapped[
        dict[str, Any] | None
    ] = mapped_column(
        JSON,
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
    # TRANSACTION RELATIONSHIP
    # ==========================================================

    transaction = relationship(
        "Transaction",
        back_populates="prediction",
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user = relationship(
        "User",
        back_populates="predictions",
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:

        return (
            f"<Prediction("
            f"id={self.prediction_id}, "
            f"transaction_id={self.transaction_id}, "
            f"user_id={self.user_id}, "
            f"prediction='{self.prediction}', "
            f"risk_level='{self.risk_level}'"
            f")>"
        )