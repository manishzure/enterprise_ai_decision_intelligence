
from datetime import date, datetime

from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Policy(Base):

    __tablename__ = "policies"

    # Database constraints
    __table_args__ = (

        # Policy number must be unique within an organization
        UniqueConstraint(
            "organization_id",
            "policy_number",
            name="uq_policy_organization_number"
        ),

        # Required for composite foreign keys referencing policies
        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_policy_id_organization"
        ),

        # Ensure the customer belongs to the same organization
        ForeignKeyConstraint(
            ["customer_id", "organization_id"],
            ["customers.id", "customers.organization_id"],
            name="fk_policy_customer_organization"
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Organization owning the policy
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    # Customer who purchased the policy
    customer_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Business policy number
    policy_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Type of insurance
    policy_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Current policy status
    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        nullable=False
    )

    # Policy start date
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # Policy end date
    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    organization = relationship(
        "Organization",
        back_populates="policies"
    )

    customer = relationship(
        "Customer",
        primaryjoin="and_(Policy.customer_id == Customer.id, "
                    "Policy.organization_id == Customer.organization_id)",
        foreign_keys="[Policy.customer_id]",
        back_populates="policies"
    )

    versions = relationship(
        "PolicyVersion",
        back_populates="policy",
        order_by="PolicyVersion.version_number"
    )

    claims = relationship(
        "Claim",
        primaryjoin="and_(Policy.id == Claim.policy_id, "
                    "Policy.organization_id == Claim.organization_id)",
        foreign_keys="[Claim.policy_id]",
        back_populates="policy"
    )
