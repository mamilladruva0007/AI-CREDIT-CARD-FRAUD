from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    DECIMAL,
    ForeignKey,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimeStampMixin


class TransactionBehavior(TimeStampMixin, Base):
    __tablename__ = "transaction_behavior"

    behavior_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    transaction_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "transactions.transaction_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
        index=True,
    )

    transaction_frequency_1h: Mapped[int | None] = mapped_column(
        Integer,
        default=0,
        nullable=True,
    )

    transaction_frequency_24h: Mapped[int | None] = mapped_column(
        Integer,
        default=0,
        nullable=True,
    )

    average_transaction_amount: Mapped[Decimal | None] = mapped_column(
        DECIMAL(12, 2),
        default=0.00,
        nullable=True,
    )

    amount_deviation: Mapped[Decimal | None] = mapped_column(
        DECIMAL(12, 4),
        default=0.0000,
        nullable=True,
    )

    transactions_last_1h: Mapped[int | None] = mapped_column(
        Integer,
        default=0,
        nullable=True,
    )

    transactions_last_24h: Mapped[int | None] = mapped_column(
        Integer,
        default=0,
        nullable=True,
    )

    distance_from_usual_location: Mapped[Decimal | None] = mapped_column(
        DECIMAL(12, 4),
        default=0.0000,
        nullable=True,
    )

    new_merchant: Mapped[bool | None] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
    )

    new_city: Mapped[bool | None] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
    )

    new_device: Mapped[bool | None] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
    )

    time_since_previous_transaction: Mapped[Decimal | None] = mapped_column(
        DECIMAL(12, 4),
        default=-1.0000,
        nullable=True,
    )

    is_new_customer: Mapped[bool | None] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
    )

    transaction = relationship(
        "Transaction",
        back_populates="behavior",
        uselist=False,
    )

    def __repr__(self) -> str:
        return (
            f"<TransactionBehavior("
            f"behavior_id={self.behavior_id}, "
            f"transaction_id={self.transaction_id}, "
            f"new_merchant={self.new_merchant}, "
            f"new_device={self.new_device}"
            f")>"
        )