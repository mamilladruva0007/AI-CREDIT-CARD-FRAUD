from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimeStampMixin


class AuthVerification(TimeStampMixin, Base):

    __tablename__ = "auth_verification"

    verification_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    verification_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    verification_code: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        index=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    attempts: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="verifications",
    )

    def __repr__(self) -> str:
        return (
            f"<AuthVerification("
            f"verification_id={self.verification_id}, "
            f"user_id={self.user_id}, "
            f"verification_type='{self.verification_type}', "
            f"attempts={self.attempts}"
            f")>"
        )