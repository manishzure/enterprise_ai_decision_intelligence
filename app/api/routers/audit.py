import math

from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status
)

from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.database.models.audit_log import AuditLog
from app.database.models.user import User

from app.api.dependencies import require_roles

from app.schemas.audit import (
    AuditLogResponse,
    AuditLogListResponse
)


router = APIRouter(
    prefix="/api/v1/audit-logs",
    tags=["Audit Logs"]
)


@router.get(
    "/",
    response_model=AuditLogListResponse
)
def get_audit_logs(

    page: int = Query(
        default=1,
        ge=1,
        description="Page number"
    ),

    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Number of records per page"
    ),

    action: str | None = Query(
        default=None,
        min_length=1,
        max_length=100
    ),

    user_id: int | None = Query(
        default=None,
        gt=0
    ),

    start_date: datetime | None = Query(
        default=None
    ),

    end_date: datetime | None = Query(
        default=None
    ),

    current_user: User = Depends(
        require_roles("admin")
    ),

    db: Session = Depends(get_db)

):

    """
    Retrieve audit logs for the authenticated user's organization.

    Admin-only endpoint.

    Supports:
    - Pagination
    - Action filtering
    - User filtering
    - Date filtering

    Organization ID is taken from the authenticated user.
    """

    # --------------------------------------------------
    # 1. Validate date range
    # --------------------------------------------------

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error": "INVALID_DATE_RANGE",
                "message": "start_date cannot be later than end_date."
            }
        )

    # --------------------------------------------------
    # 2. Organization isolation
    # --------------------------------------------------

    filters = [
        AuditLog.organization_id == current_user.organization_id
    ]

    # --------------------------------------------------
    # 3. Optional action filter
    # --------------------------------------------------

    if action is not None:

        filters.append(
            AuditLog.action == action
        )

    # --------------------------------------------------
    # 4. Optional user filter
    # --------------------------------------------------

    if user_id is not None:

        filters.append(
            AuditLog.user_id == user_id
        )

    # --------------------------------------------------
    # 5. Optional start date filter
    # --------------------------------------------------

    if start_date is not None:

        filters.append(
            AuditLog.created_at >= start_date
        )

    # --------------------------------------------------
    # 6. Optional end date filter
    # --------------------------------------------------

    if end_date is not None:

        filters.append(
            AuditLog.created_at <= end_date
        )

    # --------------------------------------------------
    # 7. Count matching records
    # --------------------------------------------------

    count_query = (
        select(func.count())
        .select_from(AuditLog)
        .where(*filters)
    )

    total = db.execute(
        count_query
    ).scalar_one()

    # --------------------------------------------------
    # 8. Calculate pagination
    # --------------------------------------------------

    total_pages = math.ceil(total / limit)

    offset = (page - 1) * limit

    # --------------------------------------------------
    # 9. Retrieve audit records
    # --------------------------------------------------

    query = (
        select(AuditLog)
        .where(*filters)
        .order_by(
            desc(AuditLog.created_at),
            desc(AuditLog.id)
        )
        .offset(offset)
        .limit(limit)
    )

    audit_logs = db.execute(
        query
    ).scalars().all()

    # --------------------------------------------------
    # 10. Return response
    # --------------------------------------------------

    return AuditLogListResponse(
        items=[
            AuditLogResponse.model_validate(log)
            for log in audit_logs
        ],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages
    )