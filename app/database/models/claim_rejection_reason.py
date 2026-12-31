
from sqlalchemy import (
    Integer,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ClaimRejectionReason(Base):

    __tablename__ = "claim_rejection_reasons"

    __table_args__ = (

        # Prevent duplicate reason assignments to the same claim
        UniqueConstraint(
            "claim_id",
            "rejection_reason_id",
            name="uq_claim_rejection_reason"
        ),

        # Claim must belong to the specified organization
        ForeignKeyConstraint(
            ["claim_id", "organization_id"],
            ["claims.id", "claims.organization_id"],
            name="fk_claim_rejection_claim_organization"
        ),

        # Rejection reason must belong to the same organization
        ForeignKeyConstraint(
            ["rejection_reason_id", "organization_id"],
            ["rejection_reasons.id", "rejection_reasons.organization_id"],
            name="fk_claim_rejection_reason_organization"
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Organization owning this association
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    # Claim associated with this rejection reason
    claim_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Rejection reason associated with this claim
    rejection_reason_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Relationships
    claim = relationship(
        "Claim",
        primaryjoin="and_(ClaimRejectionReason.claim_id == Claim.id, "
                    "ClaimRejectionReason.organization_id == Claim.organization_id)",
        foreign_keys="[ClaimRejectionReason.claim_id]",
        back_populates="rejection_reason_links"
    )

    rejection_reason = relationship(
        "RejectionReason",
        primaryjoin="and_(ClaimRejectionReason.rejection_reason_id == RejectionReason.id, "
                    "ClaimRejectionReason.organization_id == RejectionReason.organization_id)",
        foreign_keys="[ClaimRejectionReason.rejection_reason_id]",
        back_populates="claim_links"
    )
