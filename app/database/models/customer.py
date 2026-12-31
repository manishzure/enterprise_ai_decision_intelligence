
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign

from app.database.base import Base


class Customer(Base):

    __tablename__ = "customers"

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "customer_reference",
            name="uq_customer_organization_reference"
        ),
        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_customer_id_organization"
        ),
        ForeignKeyConstraint(
            ["region_id", "organization_id"],
            ["regions.id", "regions.organization_id"],
            name="fk_customer_region_organization"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    region_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    customer_reference: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    organization = relationship(
        "Organization",
        back_populates="customers"
    )

    region = relationship(
        "Region",
        primaryjoin="and_(Customer.region_id == Region.id, "
                    "Customer.organization_id == Region.organization_id)",
        foreign_keys="[Customer.region_id]",
        back_populates="customers"
    )

    policies = relationship(
        "Policy",
        primaryjoin="and_(Customer.id == Policy.customer_id, "
                    "Customer.organization_id == Policy.organization_id)",
        foreign_keys="[Policy.customer_id]",
        back_populates="customer"
    )

    claims = relationship(
        "Claim",
        primaryjoin="and_(Customer.id == Claim.customer_id, "
                    "Customer.organization_id == Claim.organization_id)",
        foreign_keys="[Claim.customer_id]",
        back_populates="customer"
    )