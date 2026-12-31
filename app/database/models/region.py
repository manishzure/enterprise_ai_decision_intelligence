
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Region(Base):

    __tablename__ = "regions"

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "name",
            name="uq_region_organization_name"
        ),
        UniqueConstraint(
            "organization_id",
            "code",
            name="uq_region_organization_code"
        ),
        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_region_id_organization"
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

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    organization = relationship(
        "Organization",
        back_populates="regions"
    )

    customers = relationship(
        "Customer",
        primaryjoin="and_(Region.id == Customer.region_id, "
                    "Region.organization_id == Customer.organization_id)",
        foreign_keys="[Customer.region_id]",
        back_populates="region"
    )

    claims = relationship(
        "Claim",
        primaryjoin="and_(Region.id == Claim.region_id, "
                    "Region.organization_id == Claim.organization_id)",
        foreign_keys="[Claim.region_id]",
        back_populates="region"
    )
