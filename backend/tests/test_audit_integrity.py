
from datetime import datetime

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.core.audit_integrity import (
    calculate_audit_hash,
    verify_audit_chain,
)
from app.models.audit_log import AuditLog


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    db = TestingSessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def make_audit_record(
    record_id=1,
    action="LOGIN_SUCCESS",
    previous_hash=None,
):
    record = AuditLog(
        id=record_id,
        user_id=None,
        action=action,
        resource="authentication",
        resource_id="100",
        details="Test audit event",
        ip_address="127.0.0.1",
        status="success",
        investigation_status="open",
        previous_hash=previous_hash,
        created_at=datetime(
            2026, 12, 11, 12, 0, 0
        ),
    )

    return record


def test_identical_records_produce_identical_hashes():
    first = make_audit_record()
    second = make_audit_record()

    first_hash = calculate_audit_hash(first, None)
    second_hash = calculate_audit_hash(second, None)

    assert first_hash == second_hash


def test_changing_audit_field_changes_hash():
    original = make_audit_record()
    modified = make_audit_record(
        action="LOGIN_FAILED"
    )

    original_hash = calculate_audit_hash(original, None)
    modified_hash = calculate_audit_hash(modified, None)

    assert original_hash != modified_hash


def test_valid_audit_chain_passes_verification(test_db):
    first = make_audit_record(record_id=1)
    first.event_hash = calculate_audit_hash(first, None)

    second = make_audit_record(
        record_id=2,
        action="LOGOUT",
        previous_hash=first.event_hash,
    )
    second.event_hash = calculate_audit_hash(
        second,
        first.event_hash,
    )

    test_db.add_all([first, second])
    test_db.commit()

    result = verify_audit_chain(test_db)

    assert result["records_checked"] == 2
    assert result["integrity_errors"] == 0
    assert result["verified"] is True
    assert result["first_failure"] is None


def test_broken_previous_hash_link_is_detected(test_db):
    first = make_audit_record(record_id=1)
    first.event_hash = calculate_audit_hash(first, None)

    second = make_audit_record(
        record_id=2,
        action="LOGOUT",
        previous_hash="incorrect_previous_hash",
    )
    second.event_hash = calculate_audit_hash(
        second,
        "incorrect_previous_hash",
    )

    test_db.add_all([first, second])
    test_db.commit()

    result = verify_audit_chain(test_db)

    assert result["verified"] is False
    assert result["integrity_errors"] >= 1
    assert "previous hash mismatch" in result["first_failure"]


def test_modified_audit_record_is_detected(test_db):
    record = make_audit_record()
    record.event_hash = calculate_audit_hash(record, None)

    test_db.add(record)
    test_db.commit()

    record.action = "LOGIN_FAILED"
    test_db.commit()

    result = verify_audit_chain(test_db)

    assert result["verified"] is False
    assert result["integrity_errors"] == 1
    assert "event hash mismatch" in result["first_failure"]


def test_empty_audit_table_passes_verification(test_db):
    result = verify_audit_chain(test_db)

    assert result["records_checked"] == 0
    assert result["integrity_errors"] == 0
    assert result["verified"] is True
    assert result["first_failure"] is None
