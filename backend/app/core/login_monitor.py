from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.audit import record_audit_event
from app.models.audit_log import AuditLog


def detect_repeated_failures(
    db: Session,
    user_id: int,
    ip_address: str | None,
    now: datetime,
) -> None:
    window_start = now - timedelta(minutes=5)

    failures = (
        db.query(AuditLog)
        .filter(
            AuditLog.user_id == user_id,
            AuditLog.action == "LOGIN_FAILED",
            AuditLog.created_at >= window_start,
        )
        .count()
    )

    existing_alert = (
        db.query(AuditLog.id)
        .filter(
            AuditLog.user_id == user_id,
            AuditLog.action == "SUSPICIOUS_REPEATED_FAILURES",
            AuditLog.created_at >= window_start,
        )
        .first()
    )

    if failures >= 3 and existing_alert is None:
        record_audit_event(
            db=db,
            user_id=user_id,
            action="SUSPICIOUS_REPEATED_FAILURES",
            resource="authentication",
            details="Three or more failed login attempts detected within five minutes",
            ip_address=ip_address,
            status="review",
        )


def detect_new_ip(
    db: Session,
    user_id: int,
    ip_address: str | None,
    now: datetime,
) -> None:
    if not ip_address:
        return

    previous_login = (
        db.query(AuditLog)
        .filter(
            AuditLog.user_id == user_id,
            AuditLog.action == "LOGIN_SUCCESS",
            AuditLog.ip_address.isnot(None),
        )
        .order_by(AuditLog.created_at.desc())
        .first()
    )

    if previous_login is None:
        return

    known_ip = (
        db.query(AuditLog.id)
        .filter(
            AuditLog.user_id == user_id,
            AuditLog.action == "LOGIN_SUCCESS",
            AuditLog.ip_address == ip_address,
        )
        .first()
    )

    if known_ip is None:
        record_audit_event(
            db=db,
            user_id=user_id,
            action="SUSPICIOUS_NEW_IP",
            resource="authentication",
            details="Successful login from a previously unrecorded IP address",
            ip_address=ip_address,
            status="review",
        )


def detect_rapid_ip_change(
    db: Session,
    user_id: int,
    ip_address: str | None,
    now: datetime,
) -> None:
    if not ip_address:
        return

    window_start = now - timedelta(minutes=10)

    recent_ips = {
        row[0]
        for row in (
            db.query(AuditLog.ip_address)
            .filter(
                AuditLog.user_id == user_id,
                AuditLog.action == "LOGIN_SUCCESS",
                AuditLog.created_at >= window_start,
                AuditLog.ip_address.isnot(None),
            )
            .distinct()
            .all()
        )
    }

    if recent_ips and ip_address not in recent_ips:
        record_audit_event(
            db=db,
            user_id=user_id,
            action="SUSPICIOUS_RAPID_IP_CHANGE",
            resource="authentication",
            details="Successful login from a different IP within ten minutes",
            ip_address=ip_address,
            status="review",
        )
