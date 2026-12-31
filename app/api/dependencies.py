
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.database.models.user import User
from app.database.models.organization import Organization


# Extract Bearer token from Authorization header.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> User:
    """
    Authenticate the request using a JWT access token.

    Returns the authenticated user from PostgreSQL.
    """

    # 1. Check whether Authorization header exists.
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "AUTHENTICATION_REQUIRED",
                "message": "Authentication token is required."
            },
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    # 2. Decode and validate JWT.
    try:

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require": ["sub", "organization_id", "exp"]
            }
        )

        user_id = int(payload["sub"])
        token_organization_id = int(payload["organization_id"])

        if user_id <= 0 or token_organization_id <= 0:
            raise ValueError("Invalid token identifiers.")

    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "INVALID_OR_EXPIRED_TOKEN",
                "message": "The authentication token is invalid or expired."
            },
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 3. Retrieve user from PostgreSQL.
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "USER_NOT_FOUND",
                "message": "Authenticated user does not exist."
            },
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 4. Verify organization ID from token.
    if user.organization_id != token_organization_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "ORGANIZATION_MISMATCH",
                "message": "Token organization does not match the user."
            },
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 5. Check whether user is active.
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "USER_INACTIVE",
                "message": "This user account is inactive."
            }
        )

    # 6. Check whether organization is active.
    organization = db.get(
        Organization,
        user.organization_id
    )

    if organization is None or not organization.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "ORGANIZATION_INACTIVE",
                "message": "This organization is inactive."
            }
        )

    # 7. Return authenticated database user.
    return user


# --------------------------------------------------
# ROLE-BASED ACCESS CONTROL
# --------------------------------------------------

VALID_ROLES = {"admin", "analyst", "viewer"}


def require_roles(*allowed_roles: str):
    """
    Reusable dependency for checking user permissions.

    Example:
        Depends(require_roles("admin"))
        Depends(require_roles("admin", "analyst"))
    """

    if not allowed_roles:
        raise ValueError("At least one allowed role must be specified.")

    invalid_roles = set(allowed_roles) - VALID_ROLES

    if invalid_roles:
        raise ValueError(
            f"Invalid roles: {invalid_roles}"
        )

    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error": "INSUFFICIENT_PERMISSIONS",
                    "message": "You do not have permission to perform this operation."
                }
            )

        return current_user

    return role_checker