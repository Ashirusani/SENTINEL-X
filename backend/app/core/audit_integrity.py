import hashlib
import json

from app.models.audit_log import AuditLog


def calculate_audit_hash(
    audit_entry: AuditLog,
    previous_hash: str | None,
) -> str:
    """Calculate a deterministic SHA-256 hash for an audit event."""

    payload = {
        "id": audit_entry.id,
        "user_id": audit_entry.user_id,
        "action": audit_entry.action,
        "resource": audit_entry.resource,
        "resource_id": audit_entry.resource_id,
        "details": audit_entry.details,
        "ip_address": audit_entry.ip_address,
        "status": audit_entry.status,
        "investigation_status": audit_entry.investigation_status,
        "reviewed_by": audit_entry.reviewed_by,
        "reviewed_at": (
            audit_entry.reviewed_at.isoformat()
            if audit_entry.reviewed_at else None
        ),
        "review_notes": audit_entry.review_notes,
        "created_at": (
            audit_entry.created_at.isoformat()
            if audit_entry.created_at else None
        ),
        "previous_hash": previous_hash,
    }

    canonical_data = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        canonical_data.encode("utf-8")
    ).hexdigest()


def verify_audit_chain(db):
    """Verify the integrity and continuity of all audit records."""

    records = (
        db.query(AuditLog)
        .order_by(AuditLog.id.asc())
        .all()
    )

    previous_hash = None
    errors = []

    for record in records:
        if record.previous_hash != previous_hash:
            errors.append(
                f"Record {record.id}: previous hash mismatch"
            )

        expected_hash = calculate_audit_hash(
            record,
            previous_hash,
        )

        if record.event_hash != expected_hash:
            errors.append(
                f"Record {record.id}: event hash mismatch"
            )

        previous_hash = record.event_hash

    return {
        "records_checked": len(records),
        "integrity_errors": len(errors),
        "verified": len(errors) == 0,
        "first_failure": errors[0] if errors else None,
    }
