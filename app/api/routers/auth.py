
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.database.models.organization import Organization
from app.database.models.user import User

from app.api.dependencies import get_current_user

from app.core.config import settings
from app.services.audit_service import create_audit_log

from app.schemas.auth import (
    UserRegistrationRequest,
    UserRegistrationResponse,
    UserLoginRequest,
    UserLoginResponse
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

logger = logging.getLogger("app.auth")


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserRegistrationResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserRegistrationRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user under an existing organization.
    """

    # 1. Check whether the organization exists.
    organization = db.get(
        Organization,
        user_data.organization_id
    )

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "ORGANIZATION_NOT_FOUND",
                "message": "The specified organization does not exist."
            }
        )

    # 2. Check whether the organization is active.
    if not organization.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "ORGANIZATION_INACTIVE",
                "message": "Users cannot register under an inactive organization."
            }
        )

    # 3. Normalize email.
    normalized_email = str(user_data.email).strip().lower()

    # 4. Check whether email already exists in this organization.
    existing_user = db.query(User).filter(
        User.organization_id == user_data.organization_id,
        User.email == normalized_email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "EMAIL_ALREADY_REGISTERED",
                "message": "This email is already registered in this organization."
            }
        )

    # 5. Hash password using Argon2.
    hashed_password = hash_password(user_data.password)

    # 6. Create new user.
    new_user = User(
        organization_id=user_data.organization_id,
        full_name=user_data.full_name.strip(),
        email=normalized_email,
        hashed_password=hashed_password,
        role="viewer",
        is_active=True
    )

    try:

        # 7. Save user in PostgreSQL.
        db.add(new_user)
        db.flush()

        # Create audit record for successful registration.
        create_audit_log(
            db=db,
            organization_id=new_user.organization_id,
            user_id=new_user.id,
            action="USER_REGISTERED",
            resource_type="USER",
            resource_id=new_user.id,
            details={
                "full_name": new_user.full_name,
                "email": new_user.email,
                "role": new_user.role
            }
        )

        # Commit user and audit record together.
        db.commit()
        db.refresh(new_user)

    except IntegrityError:

        # Roll back if a database constraint fails.
        db.rollback()

        logger.warning(
            "User registration failed due to a database constraint."
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "REGISTRATION_CONFLICT",
                "message": "The user could not be registered because of a database constraint."
            }
        )

    # 8. Log successful registration without logging credentials.
    logger.info(
        "User registered successfully: user_id=%s organization_id=%s",
        new_user.id,
        new_user.organization_id
    )

    # 9. Return safe user information.
    return new_user





@router.post(
    "/login",
    response_model=UserLoginResponse,
    status_code=status.HTTP_200_OK
)
def login_user(
    login_data: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate a user, audit login attempts,
    and generate a JWT access token.
    """

    # 1. Normalize email.
    normalized_email = str(login_data.email).strip().lower()

    # 2. Retrieve organization.
    organization = db.get(
        Organization,
        login_data.organization_id
    )

    # 3. Find user within the specified organization.
    user = db.query(User).filter(
        User.organization_id == login_data.organization_id,
        User.email == normalized_email
    ).first()

    # Helper function to record failed login attempts.
    def record_failed_login(reason: str):

        # We cannot create an audit record for a nonexistent
        # organization because audit_logs has an organization FK.
        if organization is None:
            logger.warning(
                "Failed login attempt for unknown organization_id=%s",
                login_data.organization_id
            )
            return

        create_audit_log(
            db=db,
            organization_id=organization.id,
            user_id=user.id if user else None,
            action="LOGIN_FAILED",
            resource_type="USER",
            resource_id=user.id if user else None,
            details={
                "reason": reason
            }
        )

        # Commit failed login audit event before raising HTTPException.
        db.commit()

    # 4. Validate credentials.
    if user is None or not verify_password(
        login_data.password,
        user.hashed_password
    ):
        record_failed_login("INVALID_CREDENTIALS")

        logger.warning(
            "Login failed: invalid credentials for organization_id=%s",
            login_data.organization_id
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "INVALID_CREDENTIALS",
                "message": "Email or password is incorrect."
            },
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 5. Check whether the user is active.
    if not user.is_active:

        record_failed_login("USER_INACTIVE")

        logger.warning(
            "Login failed: inactive user user_id=%s",
            user.id
        )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "USER_INACTIVE",
                "message": "This user account is inactive."
            }
        )

    # 6. Check whether the organization is active.
    if organization is None or not organization.is_active:

        record_failed_login("ORGANIZATION_INACTIVE")

        logger.warning(
            "Login failed: inactive organization organization_id=%s",
            login_data.organization_id
        )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "ORGANIZATION_INACTIVE",
                "message": "This organization is inactive."
            }
        )

    # 7. Generate JWT access token.
    access_token = create_access_token(
        user_id=user.id,
        organization_id=user.organization_id,
        role=user.role
    )

    # 8. Create successful login audit record.
    create_audit_log(
        db=db,
        organization_id=user.organization_id,
        user_id=user.id,
        action="LOGIN_SUCCESS",
        resource_type="USER",
        resource_id=user.id,
        details={
            "role": user.role
        }
    )

    # Save successful login audit event.
    db.commit()
    db.refresh(user)

    # 9. Log successful login without credentials or token.
    logger.info(
        "User login successful: user_id=%s organization_id=%s",
        user.id,
        user.organization_id
    )

    # 10. Return access token and safe user information.
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": user
    }




@router.get(
    "/me",
    response_model=UserRegistrationResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Return the authenticated user's profile.
    """

    return current_user


