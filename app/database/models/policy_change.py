
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    Text,
    ForeignKey,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class PolicyChange(Base):

    __tablename__ = "policy_changes"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Policy version associated with this change
    policy_version_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("policy_versions.id"),
        nullable=False,
        index=True
    )

    # Type of policy change
    change_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Description of the change
    change_summary: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    # When the policy change became effective or was recorded
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Record creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship with policy version
    policy_version = relationship(
        "PolicyVersion",
        back_populates="changes"
    )
