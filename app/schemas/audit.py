from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):

    id: int
    organization_id: int
    user_id: int | None

    action: str
    resource_type: str
    resource_id: str | None

    details: dict[str, Any] | None

    ip_address: str | None
    user_agent: str | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuditLogListResponse(BaseModel):

    items: list[AuditLogResponse]

    total: int
    page: int
    limit: int
    total_pages: int