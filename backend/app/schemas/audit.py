
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    action: str
    resource: str
    resource_id: str | None
    details: str | None
    ip_address: str | None
    status: str

    investigation_status: str
    reviewed_by: int | None
    reviewed_at: datetime | None
    review_notes: str | None

    created_at: datetime


class SecurityAlertUpdate(BaseModel):
    investigation_status: Literal[
        "investigating",
        "resolved",
    ]

    review_notes: str | None = Field(
        default=None,
        max_length=2000,
    )

class SecurityAlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    audit_log_id: int
    investigation_status: str
    reviewed_by: int | None
    reviewed_at: datetime | None
    review_notes: str | None
    created_at: datetime
    audit_event: AuditLogResponse | None = None
