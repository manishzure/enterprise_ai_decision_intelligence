
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    Text,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class RejectionReason(Base):

    __tablename__ = "rejection_reasons"

    # Database constraints
    __table_args__ = (

        # A reason code must be unique within an organization
        UniqueConstraint(
            "organization_id",
            "reason_code",
            name="uq_rejection_reason_organization_code"
        ),

        # Allows composite references using reason ID and organization ID
        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_rejection_reason_id_organization"
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Organization owning this rejection reason
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    # Standardized reason code
    reason_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Human-readable reason
    reason_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # Detailed explanation
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Whether this reason is currently active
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

    # Relationship with organization
    organization = relationship(
        "Organization",
        back_populates="rejection_reasons"
    )

    claim_links = relationship(
        "ClaimRejectionReason",
        primaryjoin="and_(RejectionReason.id == ClaimRejectionReason.rejection_reason_id, "
                    "RejectionReason.organization_id == ClaimRejectionReason.organization_id)",
        foreign_keys="[ClaimRejectionReason.rejection_reason_id]",
        back_populates="rejection_reason"
    )
