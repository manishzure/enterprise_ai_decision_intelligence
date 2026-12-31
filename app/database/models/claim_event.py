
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


class ClaimEvent(Base):

    __tablename__ = "claim_events"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Claim associated with this event
    claim_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("claims.id"),
        nullable=False,
        index=True
    )

    # Type of event
    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Optional description
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Who or what performed the action
    actor_type: Mapped[str] = mapped_column(
        String(30),
        default="system",
        nullable=False
    )

    # When the event happened
    event_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )

    # Record creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship with claim
    claim = relationship(
        "Claim",
        back_populates="events"
    )
