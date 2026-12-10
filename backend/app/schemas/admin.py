from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


UserRole = Literal[
    "viewer",
    "analyst",
    "investigator",
    "admin",
    "super_admin",
]


class UserRoleUpdate(BaseModel):
    role: UserRole


class UserStatusUpdate(BaseModel):
    is_active: bool


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
