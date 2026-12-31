
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegistrationRequest(BaseModel):
    """
    Data required to register a new platform user.
    """

    organization_id: int = Field(gt=0)

    full_name: str = Field(
        min_length=2,
        max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserRegistrationResponse(BaseModel):
    """
    Safe user information returned after registration.
    Password and password hash are intentionally excluded.
    """

    id: int
    organization_id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)




class UserLoginRequest(BaseModel):
    """Credentials required for user login."""

    organization_id: int = Field(gt=0)

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


class UserLoginResponse(BaseModel):
    """Response containing the JWT access token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int

    user: UserRegistrationResponse
