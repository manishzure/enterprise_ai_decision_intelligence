
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    Date,
    DateTime,
    Numeric,
    Text,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class PolicyVersion(Base):

    __tablename__ = "policy_versions"

    # Database constraints
    __table_args__ = (

        # A policy cannot have duplicate version numbers
        UniqueConstraint(
            "policy_id",
            "version_number",
            name="uq_policy_version_number"
        ),

        # Allows claims to reference a version together with its parent policy
        UniqueConstraint(
            "id",
            "policy_id",
            name="uq_policy_version_id_policy"
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Parent policy
    policy_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("policies.id"),
        nullable=False,
        index=True
    )

    # Version number: 1, 2, 3...
    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    # Date from which this version becomes effective
    effective_from: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # Date until which this version is effective
    effective_to: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    # Maximum insurance coverage
    coverage_limit: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False
    )

    # Amount paid by customer before coverage applies
    deductible: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        default=0,
        nullable=False
    )

    # Waiting period in days
    waiting_period_days: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    # Policy terms and conditions
    terms_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship with parent policy
    policy = relationship(
        "Policy",
        back_populates="versions"
    )

    claims = relationship(
        "Claim",
        primaryjoin="and_(PolicyVersion.id == Claim.policy_version_id, "
                    "PolicyVersion.policy_id == Claim.policy_id)",
        foreign_keys="[Claim.policy_version_id]",
        back_populates="policy_version"
    )

    changes = relationship(
        "PolicyChange",
        back_populates="policy_version"
    )
