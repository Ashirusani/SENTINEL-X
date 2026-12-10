from fastapi import APIRouter, Depends

from app.core.dependencies import require_roles
from app.models.user import User


router = APIRouter(
    prefix="/api/v1/access-control",
    tags=["Access Control"],
)


@router.get("/viewer")
def viewer_access(
    current_user: User = Depends(require_roles("viewer", "analyst", "investigator", "admin", "super_admin")),
):
    return {
        "message": "Access granted to SENTINEL-X",
        "required_access": "viewer or higher",
        "user": current_user.email,
        "role": current_user.role,
    }


@router.get("/analyst")
def analyst_access(
    current_user: User = Depends(require_roles("analyst", "investigator", "admin", "super_admin")),
):
    return {
        "message": "Analyst access granted",
        "user": current_user.email,
        "role": current_user.role,
    }


@router.get("/investigator")
def investigator_access(
    current_user: User = Depends(require_roles("investigator", "admin", "super_admin")),
):
    return {
        "message": "Investigator access granted",
        "user": current_user.email,
        "role": current_user.role,
    }


@router.get("/admin")
def admin_access(
    current_user: User = Depends(require_roles("admin", "super_admin")),
):
    return {
        "message": "Administrator access granted",
        "user": current_user.email,
        "role": current_user.role,
    }


@router.get("/super-admin")
def super_admin_access(
    current_user: User = Depends(require_roles("super_admin")),
):
    return {
        "message": "Super administrator access granted",
        "user": current_user.email,
        "role": current_user.role,
    }
