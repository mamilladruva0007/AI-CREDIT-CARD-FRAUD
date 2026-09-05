from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimeStampMixin


class LoginHistory(TimeStampMixin, Base):
    __tablename__ = "login_history"

    # ==========================================================
    # PRIMARY KEY
    # ==========================================================

    login_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    # ==========================================================
    # USER OWNERSHIP
    # ==========================================================

    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # ==========================================================
    # LOGIN INFORMATION
    # ==========================================================

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    device_identifier: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    ip_address: Mapped[str | None] = mapped_column(
        String(45),
        nullable=True,
    )

    user_agent: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ==========================================================
    # LOGIN STATUS
    # ==========================================================

    login_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # ==========================================================
    # LOGIN TIME
    # ==========================================================

    login_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    # ==========================================================
    # USER RELATIONSHIP
    # ==========================================================

    user = relationship(
        "User",
        back_populates="login_history",
    )

    # ==========================================================
    # REPRESENTATION
    # ==========================================================

    def __repr__(self) -> str:
        return (
            f"<LoginHistory("
            f"login_id={self.login_id}, "
            f"user_id={self.user_id}, "
            f"email='{self.email}', "
            f"login_status='{self.login_status}'"
            f")>"
        )