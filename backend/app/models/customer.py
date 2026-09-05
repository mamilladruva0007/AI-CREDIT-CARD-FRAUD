from datetime import date
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DECIMAL,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimeStampMixin


class Customer(TimeStampMixin, Base):

    __tablename__ = "customers"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    customer_id: Mapped[int] = mapped_column(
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
    # CUSTOMER INFORMATION
    # ==========================================================

    cc_num: Mapped[str | None] = mapped_column(
        String(20),
        unique=True,
        nullable=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    phone_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # ==========================================================
    # PROFILE INFORMATION
    # ==========================================================

    gender: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    dob: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    job: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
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
    # VERIFICATION STATUS
    # ==========================================================

    email_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    phone_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # ==========================================================
    # ACCOUNT STATUS
    # ==========================================================

    account_status: Mapped[str] = mapped_column(
        String(20),
        default="ACTIVE",
        nullable=False,
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:
        return (
            f"<Customer("
            f"customer_id={self.customer_id}, "
            f"user_id={self.user_id}, "
            f"name='{self.name}', "
            f"email='{self.email}'"
            f")>"
        )