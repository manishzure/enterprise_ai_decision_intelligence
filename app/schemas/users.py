
from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime


class UserListResponse(BaseModel):
    """
    Safe user information for the organization user list.

    Password and password hash are never exposed.
    """

    id: int
    organization_id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



from typing import Literal


class UserRoleUpdateRequest(BaseModel):
    """
    Request to update an organization's user role.
    """

    role: Literal["admin", "analyst", "viewer"]



class UserStatusUpdateRequest(BaseModel):
    """
    Request to activate or deactivate a user account.
    """

    is_active: bool