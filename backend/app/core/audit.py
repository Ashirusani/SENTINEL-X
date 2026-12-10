from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.core.audit_integrity import calculate_audit_hash


AUDIT_CHAIN_LOCK_ID = 73519042


def record_audit_event(
    db: Session,
    action: str,
    resource: str,
    user_id: int | None = None,
    resource_id: str | None = None,
    details: str | None = None,
    ip_address: str | None = None,
    status: str = "success",
    investigation_status: str = "open",
    reviewed_by: int | None = None,
    reviewed_at: datetime | None = None,
    review_notes: str | None = None,
) -> AuditLog:

    # Serialize audit writers to prevent competing hash-chain links.
    db.execute(
        text("SELECT pg_advisory_xact_lock(:lock_id)"),
        {"lock_id": AUDIT_CHAIN_LOCK_ID},
    )

    # Find the latest audit record.
    latest_record = (
        db.query(AuditLog)
        .order_by(AuditLog.id.desc())
        .first()
    )

    previous_hash = None

    if latest_record is not None:
        if not latest_record.event_hash:
            raise RuntimeError(
                "Latest audit record has no integrity hash. "
                "Refusing to extend an incomplete audit chain."
            )

        previous_hash = latest_record.event_hash

    # Obtain the next ID and database timestamp before insertion.
    next_id, created_at = db.execute(
        text(
            "SELECT nextval('public.audit_logs_id_seq'::regclass), "
            "clock_timestamp()"
        )
    ).one()

    # Build the complete audit record.
    audit_entry = AuditLog(
        id=next_id,
        user_id=user_id,
        action=action,
        resource=resource,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
        status=status,
        investigation_status=investigation_status,
        reviewed_by=reviewed_by,
        reviewed_at=reviewed_at,
        review_notes=review_notes,
        previous_hash=previous_hash,
        created_at=created_at,
    )

    # Calculate the hash before inserting.
    audit_entry.event_hash = calculate_audit_hash(
        audit_entry,
        previous_hash,
    )

    # Insert the completed record once.
    db.add(audit_entry)
    db.flush()

    return audit_entry
