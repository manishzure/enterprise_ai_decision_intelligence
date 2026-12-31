
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Claim(Base):

    __tablename__ = "claims"

    # Database constraints
    __table_args__ = (

        # Claim number must be unique within an organization
        UniqueConstraint(
            "organization_id",
            "claim_number",
            name="uq_claim_organization_number"
        ),

        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_claim_id_organization"
        ),

        # Customer must belong to the same organization
        ForeignKeyConstraint(
            ["customer_id", "organization_id"],
            ["customers.id", "customers.organization_id"],
            name="fk_claim_customer_organization"
        ),

        # Region must belong to the same organization
        ForeignKeyConstraint(
            ["region_id", "organization_id"],
            ["regions.id", "regions.organization_id"],
            name="fk_claim_region_organization"
        ),

        # Policy must belong to the same organization
        ForeignKeyConstraint(
            ["policy_id", "organization_id"],
            ["policies.id", "policies.organization_id"],
            name="fk_claim_policy_organization"
        ),

        # Policy version must belong to the selected policy
        ForeignKeyConstraint(
            ["policy_version_id", "policy_id"],
            ["policy_versions.id", "policy_versions.policy_id"],
            name="fk_claim_policy_version_policy"
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Organization owning the claim
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    # Customer who submitted the claim
    customer_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Region associated with the claim
    region_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Insurance policy
    policy_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Exact policy version applicable to this claim
    policy_version_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Business claim number
    claim_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Type of claim
    claim_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Amount requested by customer
    claim_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    # Amount approved by insurance company
    approved_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True
    )

    # Date of incident
    incident_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # Date claim was submitted
    submission_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True
    )

    # Claim status
    status: Mapped[str] = mapped_column(
        String(30),
        default="submitted",
        nullable=False,
        index=True
    )

    # Date of final decision
    decision_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    # Record creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships

    organization = relationship(
        "Organization",
        back_populates="claims"
    )

    customer = relationship(
        "Customer",
        primaryjoin="and_(Claim.customer_id == Customer.id, "
                    "Claim.organization_id == Customer.organization_id)",
        foreign_keys="[Claim.customer_id]",
        back_populates="claims"
    )

    region = relationship(
        "Region",
        primaryjoin="and_(Claim.region_id == Region.id, "
                    "Claim.organization_id == Region.organization_id)",
        foreign_keys="[Claim.region_id]",
        back_populates="claims"
    )

    policy = relationship(
        "Policy",
        primaryjoin="and_(Claim.policy_id == Policy.id, "
                    "Claim.organization_id == Policy.organization_id)",
        foreign_keys="[Claim.policy_id]",
        back_populates="claims"
    )

    policy_version = relationship(
        "PolicyVersion",
        primaryjoin="and_(Claim.policy_version_id == PolicyVersion.id, "
                    "Claim.policy_id == PolicyVersion.policy_id)",
        foreign_keys="[Claim.policy_version_id]",
        back_populates="claims"
    )

    events = relationship(
        "ClaimEvent",
        back_populates="claim",
        order_by="ClaimEvent.event_timestamp"
    )

    rejection_reason_links = relationship(
        "ClaimRejectionReason",
        primaryjoin="and_(Claim.id == ClaimRejectionReason.claim_id, "
                    "Claim.organization_id == ClaimRejectionReason.organization_id)",
        foreign_keys="[ClaimRejectionReason.claim_id]",
        back_populates="claim"
    )