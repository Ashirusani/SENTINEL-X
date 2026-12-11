from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.security_alert import SecurityAlert
from app.schemas.audit import (
    AuditLogResponse,
    SecurityAlertUpdate,
    SecurityAlertResponse,
)

from app.core.database import get_db
from app.core.audit import record_audit_event
from app.core.audit_integrity import verify_audit_chain
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User
from app.schemas.admin import (
    AdminUserResponse,
    UserRoleUpdate,
    UserStatusUpdate,
)

router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Administration"],
)

SUPER_ADMIN_MANAGEMENT_LOCK_ID = 73519044


def acquire_super_admin_management_lock(db: Session) -> None:
    if db.get_bind().dialect.name == "postgresql":
        db.execute(
            text("SELECT pg_advisory_xact_lock(:lock_id)"),
            {"lock_id": SUPER_ADMIN_MANAGEMENT_LOCK_ID},
        )


def protect_last_super_admin(
    db: Session,
    target: User,
) -> None:
    if target.role != "super_admin" or not target.is_active:
        return

    active_super_admins = (
        db.query(User)
        .filter(
            User.role == "super_admin",
            User.is_active.is_(True),
        )
        .order_by(User.id)
        .with_for_update()
        .all()
    )

    if len(active_super_admins) <= 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot remove the last active super administrator",
        )


def get_client_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


@router.get(
    "/users",
    response_model=list[AdminUserResponse],
)
def list_users(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    users = db.query(User).order_by(User.id).all()

    try:
        record_audit_event(
            db=db,
            user_id=current_user.id,
            action="users.listed",
            resource="user",
            details="Administrator viewed the user list",
            ip_address=get_client_ip(request),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    return users


@router.patch(
    "/security-alerts/{alert_id}",
    response_model=SecurityAlertResponse,
)
def update_security_alert(
    alert_id: int,
    alert_data: SecurityAlertUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    alert = (
        db.query(SecurityAlert)
        .filter(SecurityAlert.id == alert_id)
        .with_for_update()
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Security alert not found",
        )

    audit_event = (
        db.query(AuditLog)
        .filter(AuditLog.id == alert.audit_log_id)
        .first()
    )

    if audit_event is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Original audit event is missing",
        )

    old_status = alert.investigation_status
    new_status = alert_data.investigation_status

    allowed_transitions = {
        "open": {"investigating"},
        "investigating": {"resolved"},
        "resolved": set(),
    }

    if new_status not in allowed_transitions.get(old_status, set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Invalid investigation transition: "
                f"{old_status} to {new_status}"
            ),
        )

    review_time = datetime.now(timezone.utc)

    alert.investigation_status = new_status
    alert.reviewed_by = current_user.id
    alert.reviewed_at = review_time

    if alert_data.review_notes is not None:
        alert.review_notes = alert_data.review_notes

    try:
        record_audit_event(
            db=db,
            user_id=current_user.id,
            action="security_alert.updated",
            resource="security_alert",
            resource_id=str(alert.id),
            details=(
                f"Original audit event ID: {alert.audit_log_id}; "
                f"Previous status: {old_status}; "
                f"New status: {new_status}; "
                f"Reviewer ID: {current_user.id}; "
                f"Review notes: "
                f"{alert_data.review_notes or 'No additional notes'}"
            ),
            ip_address=get_client_ip(request),
            status="success",
        )

        db.commit()
        db.refresh(alert)

    except Exception:
        db.rollback()
        raise

    return {
        "id": alert.id,
        "audit_log_id": alert.audit_log_id,
        "investigation_status": alert.investigation_status,
        "reviewed_by": alert.reviewed_by,
        "reviewed_at": alert.reviewed_at,
        "review_notes": alert.review_notes,
        "created_at": alert.created_at,
        "audit_event": audit_event,
    }



@router.patch(
    "/users/{user_id}/role",
    response_model=AdminUserResponse,
)
def update_user_role(
    user_id: int,
    role_data: UserRoleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("super_admin")
    ),
):
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot change your own role",
        )

    try:
        acquire_super_admin_management_lock(db)

        target = (
            db.query(User)
            .filter(User.id == user_id)
            .with_for_update()
            .first()
        )

        if target is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        old_role = target.role
        new_role = role_data.role

        if old_role == new_role:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already has this role",
            )

        if (
            target.role in {"admin", "super_admin"}
            and current_user.role != "super_admin"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only a super administrator can manage privileged accounts",
            )

        if target.role == "super_admin" and new_role != "super_admin":
            protect_last_super_admin(db, target)

        target.role = new_role

        record_audit_event(
            db=db,
            user_id=current_user.id,
            action="user.role_updated",
            resource="user",
            resource_id=str(target.id),
            details=(
                f"Role changed from {old_role} "
                f"to {new_role} by super administrator "
                f"{current_user.id}"
            ),
            ip_address=get_client_ip(request),
            status="success",
        )

        db.commit()
        db.refresh(target)

        return target

    except Exception:
        db.rollback()
        raise


@router.patch(
    "/users/{user_id}/status",
    response_model=AdminUserResponse,
)
def update_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot change your own account status",
        )

    try:
        acquire_super_admin_management_lock(db)

        target = (
            db.query(User)
            .filter(User.id == user_id)
            .with_for_update()
            .first()
        )

        if target is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        if (
            target.role in {"admin", "super_admin"}
            and current_user.role != "super_admin"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only a super administrator can manage privileged accounts",
            )

        if target.role == "super_admin" and not status_data.is_active:
            protect_last_super_admin(db, target)

        old_status = target.is_active
        target.is_active = status_data.is_active

        record_audit_event(
            db=db,
            user_id=current_user.id,
            action="user.status_updated",
            resource="user",
            resource_id=str(target.id),
            details=(
                f"Account status changed from "
                f"{old_status} to {target.is_active}"
            ),
            ip_address=get_client_ip(request),
            status="success",
        )

        db.commit()
        db.refresh(target)

        return target

    except Exception:
        db.rollback()
        raise


@router.get(
    "/audit-logs",
    response_model=list[AuditLogResponse],
)
def list_audit_logs(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    logs = (
        db.query(AuditLog)
        .order_by(
            AuditLog.created_at.desc(),
            AuditLog.id.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    return logs


SECURITY_ALERT_TYPES = {
    "SUSPICIOUS_REPEATED_FAILURES",
    "SUSPICIOUS_NEW_IP",
    "SUSPICIOUS_RAPID_IP_CHANGE",
    "ACCOUNT_LOCKED",
}


@router.get(
    "/security-alerts",
    response_model=list[SecurityAlertResponse],
)
def list_security_alerts(
    alert_type: str | None = Query(default=None),
    investigation_status: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    query = (
        db.query(SecurityAlert, AuditLog)
        .join(
            AuditLog,
            SecurityAlert.audit_log_id == AuditLog.id,
        )
        .filter(AuditLog.action.in_(SECURITY_ALERT_TYPES))
    )

    if alert_type is not None:
        if alert_type not in SECURITY_ALERT_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Invalid security alert type",
            )

        query = query.filter(AuditLog.action == alert_type)

    if investigation_status is not None:
        allowed_statuses = {
            "open",
            "investigating",
            "resolved",
        }

        if investigation_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid investigation status",
            )

        query = query.filter(
            SecurityAlert.investigation_status == investigation_status
        )

    results = (
        query.order_by(
            AuditLog.created_at.desc(),
            AuditLog.id.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": alert.id,
            "audit_log_id": alert.audit_log_id,
            "investigation_status": alert.investigation_status,
            "reviewed_by": alert.reviewed_by,
            "reviewed_at": alert.reviewed_at,
            "review_notes": alert.review_notes,
            "created_at": alert.created_at,
            "audit_event": audit_event,
        }
        for alert, audit_event in results
    ]


@router.get(
    "/audit-integrity",
    tags=["Audit Security"],
)
def check_audit_integrity(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "super_admin")
    ),
):
    return verify_audit_chain(db)
