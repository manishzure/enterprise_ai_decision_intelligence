
from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Organization(Base):

    __tablename__ = "organizations"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    # Organization name
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # Unique organization identifier
    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    # Industry
    industry: Mapped[str] = mapped_column(
        String(100),
        default="insurance",
        nullable=False
    )

    # Organization status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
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

    # Relationship with regions
    regions = relationship(
        "Region",
        back_populates="organization"
    )


    customers = relationship(
        "Customer",
        back_populates="organization"
    )


    policies = relationship(
        "Policy",
        back_populates="organization"
    )


    claims = relationship(
        "Claim",
        back_populates="organization"
    )

    rejection_reasons = relationship(
        "RejectionReason",
        back_populates="organization"
    )

    users = relationship(
        "User",
        back_populates="organization"
    )


    
