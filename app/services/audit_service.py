
from typing import Any

from sqlalchemy.orm import Session

from app.database.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    organization_id: int,
    action: str,
    resource_type: str,
    user_id: int | None = None,
    resource_id: str | int | None = None,
    details: dict[str, Any] | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> AuditLog:
    """
    Add an audit event to the current database transaction.

    This function does not commit the transaction.
    The calling API is responsible for committing or rolling back.
    """

    audit_log = AuditLog(
        organization_id=organization_id,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        details=details or {},
        ip_address=ip_address[:45] if ip_address else None,
        user_agent=user_agent[:500] if user_agent else None
    )

    db.add(audit_log)

    # Send the INSERT to the database without committing.
    db.flush()

    return audit_log

