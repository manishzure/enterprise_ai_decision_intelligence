
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.database.models.user import User

from app.api.dependencies import require_roles

from app.services.audit_service import create_audit_log

from app.schemas.users import (
    UserListResponse,
    UserRoleUpdateRequest,
    UserStatusUpdateRequest
)

logger = logging.getLogger("app.users")

router = APIRouter(
    prefix="/api/v1/users",
    tags=["User Management"]
)


# --------------------------------------------------
# 1. LIST USERS IN AUTHENTICATED ORGANIZATION
# --------------------------------------------------

@router.get(
    "/",
    response_model=list[UserListResponse]
)
def list_organization_users(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    Return users belonging to the authenticated
    administrator's organization.
    """

    organization_id = current_user.organization_id

    statement = (
        select(User)
        .where(User.organization_id == organization_id)
        .order_by(User.id)
    )

    users = db.scalars(statement).all()

    logger.info(
        "Organization users retrieved: admin_id=%s organization_id=%s count=%s",
        current_user.id,
        organization_id,
        len(users)
    )

    return users


# --------------------------------------------------
# 2. UPDATE USER ROLE + AUDIT LOG
# --------------------------------------------------

@router.patch(
    "/{user_id}/role",
    response_model=UserListResponse
)
def update_user_role(
    user_id: int,
    role_data: UserRoleUpdateRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    Allow an administrator to update a user's role
    within their own organization.
    """

    organization_id = current_user.organization_id

    # 1. Prevent administrators from changing their own role.
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "SELF_ROLE_CHANGE_NOT_ALLOWED",
                "message": "Administrators cannot change their own role."
            }
        )

    # 2. Find target user within the administrator's organization.
    target_user = db.scalar(
        select(User).where(
            User.id == user_id,
            User.organization_id == organization_id
        )
    )

    if target_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "USER_NOT_FOUND",
                "message": "User was not found in your organization."
            }
        )

    new_role = role_data.role
    old_role = target_user.role

    # 3. Prevent accidental demotion of the last active admin.
    if (
        old_role == "admin"
        and new_role != "admin"
        and target_user.is_active
    ):

        active_admin_count = db.scalar(
            select(func.count(User.id)).where(
                User.organization_id == organization_id,
                User.role == "admin",
                User.is_active.is_(True)
            )
        )

        if active_admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "error": "LAST_ACTIVE_ADMIN",
                    "message": (
                        "The last active administrator "
                        "cannot be demoted."
                    )
                }
            )

    # 4. Only update and audit if the role actually changes.
    if old_role != new_role:

        target_user.role = new_role

        # 5. Create audit record in the same transaction.
        create_audit_log(
            db=db,
            organization_id=organization_id,
            user_id=current_user.id,
            action="USER_ROLE_UPDATED",
            resource_type="USER",
            resource_id=target_user.id,
            details={
                "old_role": old_role,
                "new_role": new_role
            }
        )

        # User update and audit record commit together.
        db.commit()
        db.refresh(target_user)

        logger.info(
            "User role updated: admin_id=%s target_user_id=%s "
            "organization_id=%s old_role=%s new_role=%s",
            current_user.id,
            target_user.id,
            organization_id,
            old_role,
            new_role
        )

    return target_user


# --------------------------------------------------
# 3. ACTIVATE OR DEACTIVATE USER + AUDIT LOG
# --------------------------------------------------

@router.patch(
    "/{user_id}/status",
    response_model=UserListResponse
)
def update_user_status(
    user_id: int,
    status_data: UserStatusUpdateRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    Allow an administrator to activate or deactivate
    a user within their own organization.
    """

    organization_id = current_user.organization_id

    # 1. Prevent administrators from deactivating themselves.
    if user_id == current_user.id and not status_data.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "SELF_DEACTIVATION_NOT_ALLOWED",
                "message": (
                    "Administrators cannot deactivate "
                    "their own account."
                )
            }
        )

    # 2. Find target user inside the same organization.
    target_user = db.scalar(
        select(User).where(
            User.id == user_id,
            User.organization_id == organization_id
        )
    )

    if target_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "USER_NOT_FOUND",
                "message": "User was not found in your organization."
            }
        )

    new_status = status_data.is_active
    old_status = target_user.is_active

    # 3. Prevent deactivation of the last active administrator.
    if (
        target_user.role == "admin"
        and old_status
        and not new_status
    ):

        active_admin_count = db.scalar(
            select(func.count(User.id)).where(
                User.organization_id == organization_id,
                User.role == "admin",
                User.is_active.is_(True)
            )
        )

        if active_admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "error": "LAST_ACTIVE_ADMIN",
                    "message": (
                        "The last active administrator "
                        "cannot be deactivated."
                    )
                }
            )

    # 4. Only update and audit if status actually changes.
    if old_status != new_status:

        target_user.is_active = new_status

        # 5. Determine the audit action.
        audit_action = (
            "USER_ACTIVATED"
            if new_status
            else "USER_DEACTIVATED"
        )

        # 6. Create audit record in the same transaction.
        create_audit_log(
            db=db,
            organization_id=organization_id,
            user_id=current_user.id,
            action=audit_action,
            resource_type="USER",
            resource_id=target_user.id,
            details={
                "old_is_active": old_status,
                "new_is_active": new_status
            }
        )

        # User update and audit record commit together.
        db.commit()
        db.refresh(target_user)

        logger.info(
            "User status updated: admin_id=%s target_user_id=%s "
            "organization_id=%s old_status=%s new_status=%s",
            current_user.id,
            target_user.id,
            organization_id,
            old_status,
            new_status
        )

    return target_user
