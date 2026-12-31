
from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class User(Base):

    __tablename__ = "users"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Organization reference
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )

    # User's full name
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # User email
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Secure password hash
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # User role
    role: Mapped[str] = mapped_column(
        String(30),
        default="viewer",
        server_default="viewer",
        nullable=False
    )

    # User account status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Update timestamp
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationship with organization
    organization = relationship(
        "Organization",
        back_populates="users"
    )

    # Ensure email is unique within each organization
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "email",
            name="uq_users_organization_email"
        ),

        CheckConstraint(
            "role IN ('admin', 'analyst', 'viewer')",
            name="ck_users_role"
        ),
    )
