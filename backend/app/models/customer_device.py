from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimeStampMixin


class CustomerDevice(TimeStampMixin, Base):

    __tablename__ = "customer_devices"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    device_id: Mapped[int] = mapped_column(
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
    # DEVICE INFORMATION
    # ==========================================================

    device_identifier: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    device_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    browser: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    operating_system: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # ==========================================================
    # DEVICE TIMESTAMPS
    # ==========================================================

    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # ==========================================================
    # TRUST STATUS
    # ==========================================================

    is_trusted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user = relationship(
        "User",
        back_populates="devices",
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:

        return (
            f"<CustomerDevice("
            f"device_id={self.device_id}, "
            f"user_id={self.user_id}, "
            f"device_identifier='{self.device_identifier}', "
            f"is_trusted={self.is_trusted}"
            f")>"
        )