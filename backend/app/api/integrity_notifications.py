
import hashlib
import hmac
import json
import logging
import re
import secrets
import time

from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.audit import record_audit_event
from app.core.config import settings
from app.core.database import get_db
from app.models.integrity_notification import IntegrityNotification


router = APIRouter(
    prefix="/api/v1/integrity-notifications",
    tags=["Integrity Notifications"],
)

logger = logging.getLogger("sentinelx.integrity_notifications")

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SECRET_FILE = (
    PROJECT_ROOT
    / "security"
    / "credentials"
    / "windows_integrity_secret.txt"
)

MAX_BODY_SIZE = 16 * 1024
ALLOWED_EVENTS = {
    "INTEGRITY_CHECK_OK",
    "INTEGRITY_FAILURE",
    "INTEGRITY_FAILURE_STILL_ACTIVE",
    "INTEGRITY_RECOVERED",
}


class IntegrityPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["healthy", "failed", "error"]
    last_check_utc: datetime
    records_checked: int = Field(ge=0, le=100000000)
    first_failure: int | None = Field(default=None, ge=1)
    reason: str | None = Field(default=None, max_length=500)
    last_event: Literal[
        "INTEGRITY_CHECK_OK",
        "INTEGRITY_FAILURE",
        "INTEGRITY_FAILURE_STILL_ACTIVE",
        "INTEGRITY_RECOVERED",
    ]


def get_secret() -> bytes:
    try:
        secret = SECRET_FILE.read_bytes().strip()
    except OSError:
        logger.critical("Windows integrity credential unavailable")
        raise HTTPException(
            status_code=503,
            detail="Integrity notification service unavailable",
        )

    if len(secret) != 64:
        logger.critical("Windows integrity credential has invalid length")
        raise HTTPException(
            status_code=503,
            detail="Integrity notification service unavailable",
        )

    try:
        bytes.fromhex(secret.decode("ascii"))
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(
            status_code=503,
            detail="Integrity notification service unavailable",
        )

    return bytes.fromhex(secret.decode("ascii"))


def get_source_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


@router.post("/windows")
async def receive_windows_integrity_notification(
    request: Request,
    db: Session = Depends(get_db),
):
    source_ip = get_source_ip(request)

    if source_ip != settings.windows_integrity_source_ip:
        raise HTTPException(
            status_code=403,
            detail="Source IP not permitted",
        )

    body_chunks = []
    body_size = 0

    async for chunk in request.stream():
        body_size += len(chunk)

        if body_size > MAX_BODY_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Notification body too large",
            )

        body_chunks.append(chunk)

    raw_body = b"".join(body_chunks)

    timestamp_header = request.headers.get("X-SENTINEL-Timestamp", "")
    nonce = request.headers.get("X-SENTINEL-Nonce", "")
    supplied_signature = request.headers.get(
        "X-SENTINEL-Signature", ""
    )

    if not re.fullmatch(r"[0-9]{10}", timestamp_header):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication",
        )

    if not re.fullmatch(r"[0-9a-f]{32}", nonce):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication",
        )

    if not re.fullmatch(r"[0-9a-f]{64}", supplied_signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication",
        )

    timestamp = int(timestamp_header)

    if abs(int(time.time()) - timestamp) > settings.windows_integrity_max_age:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication",
        )

    secret = get_secret()

    signed_data = (
        timestamp_header.encode("ascii")
        + b"."
        + nonce.encode("ascii")
        + b"."
        + raw_body
    )

    expected_signature = hmac.new(
        secret,
        signed_data,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        supplied_signature,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication",
        )

    try:
        payload = IntegrityPayload.model_validate_json(raw_body)
    except ValidationError:
        raise HTTPException(
            status_code=422,
            detail="Invalid notification payload",
        )

    event_type = payload.last_event
    allowed_statuses_by_event = {
        "INTEGRITY_CHECK_OK": {"healthy"},
        "INTEGRITY_FAILURE": {"failed", "error"},
        "INTEGRITY_FAILURE_STILL_ACTIVE": {"failed", "error"},
        "INTEGRITY_RECOVERED": {"healthy"},
    }

    if payload.status not in allowed_statuses_by_event[event_type]:
        raise HTTPException(
            status_code=422,
            detail="Inconsistent notification state",
        )

    event_time = payload.last_check_utc

    if event_time.tzinfo is None:
        raise HTTPException(
            status_code=422,
            detail="Timezone-aware timestamp required",
        )

    if abs(
        (datetime.now(timezone.utc) - event_time).total_seconds()
    ) > settings.windows_integrity_max_age:
        raise HTTPException(
            status_code=422,
            detail="Notification timestamp outside allowed window",
        )

    if event_type in {
        "INTEGRITY_FAILURE",
        "INTEGRITY_FAILURE_STILL_ACTIVE",
    }:
        if payload.status != "failed" or not payload.reason:
            raise HTTPException(
                status_code=422,
                detail="Failure notification is incomplete",
            )

    if event_type == "INTEGRITY_CHECK_OK":
        if payload.status != "healthy":
            raise HTTPException(
                status_code=422,
                detail="Healthy notification is inconsistent",
            )

    if event_type == "INTEGRITY_RECOVERED":
        if payload.status != "healthy":
            raise HTTPException(
                status_code=422,
                detail="Recovery notification is inconsistent",
            )

    payload_sha256 = hashlib.sha256(raw_body).hexdigest()

    try:
        notification = IntegrityNotification(
            event_type=event_type,
            status=payload.status,
            event_timestamp=event_time,
            records_checked=payload.records_checked,
            first_failure=payload.first_failure,
            reason=payload.reason,
            source_ip=source_ip,
            nonce=nonce,
            payload_sha256=payload_sha256,
        )

        db.add(notification)
        db.flush()

        if event_type in {
            "INTEGRITY_FAILURE",
            "INTEGRITY_RECOVERED",
        }:
            record_audit_event(
                db=db,
                action=f"windows.{event_type.lower()}",
                resource="windows_integrity_monitor",
                resource_id=str(notification.id),
                details=(
                    f"Event: {event_type}; "
                    f"Status: {payload.status}; "
                    f"Records checked: {payload.records_checked}; "
                    f"First failure: {payload.first_failure}; "
                    f"Reason: {payload.reason or 'None'}; "
                    f"Payload SHA256: {payload_sha256}"
                ),
                ip_address=source_ip,
                status="success",
            )

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Notification already received",
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Integrity notification database failure")
        raise HTTPException(
            status_code=503,
            detail="Notification storage unavailable",
        )

    except Exception:
        db.rollback()
        logger.exception("Integrity notification processing failure")
        raise HTTPException(
            status_code=500,
            detail="Notification processing failed",
        )

    return {
        "status": "received",
        "notification_id": notification.id,
        "event": event_type,
        "message": "Windows integrity notification stored",
    }
