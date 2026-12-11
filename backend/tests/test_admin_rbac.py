
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.dependencies import get_current_user
from app.core.database import Base, get_db
from app.models.user import User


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


@pytest.fixture
def client(test_db):
    def override_db():
        yield test_db

    app.dependency_overrides[get_db] = override_db

    with TestClient(
        app,
        base_url="http://127.0.0.1",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def make_user(role, user_id=100):
    return User(
        id=user_id,
        full_name="RBAC Test User",
        email=f"rbac-{user_id}@example.com",
        hashed_password="not-a-real-password",
        role=role,
        is_active=True,
    )


def add_target_user(db, role, user_id=200):
    target = make_user(role, user_id)
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


def test_non_super_admin_cannot_update_user_role(client):
    for role in ["viewer", "analyst", "investigator", "admin"]:
        app.dependency_overrides[get_current_user] = (
            lambda role=role: make_user(role)
        )

        response = client.patch(
            "/api/v1/admin/users/200/role",
            json={"role": "analyst"},
        )

        assert response.status_code == 403


def test_super_admin_can_update_user_role(
    client,
    test_db,
    monkeypatch,
):
    target = add_target_user(test_db, "viewer")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    monkeypatch.setattr(
        "app.api.admin.record_audit_event",
        lambda **kwargs: None,
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/role",
        json={"role": "analyst"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "analyst"


def test_super_admin_cannot_change_own_role(client):
    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        "/api/v1/admin/users/100/role",
        json={"role": "analyst"},
    )

    assert response.status_code == 403


def test_last_super_admin_cannot_be_demoted(
    client,
    test_db,
):
    target = add_target_user(test_db, "super_admin")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/role",
        json={"role": "admin"},
    )

    assert response.status_code == 409

    test_db.refresh(target)
    assert target.role == "super_admin"


def test_missing_user_returns_404(client):
    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        "/api/v1/admin/users/999/role",
        json={"role": "analyst"},
    )

    assert response.status_code == 404


def test_unchanged_role_returns_409(
    client,
    test_db,
):
    target = add_target_user(test_db, "viewer")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/role",
        json={"role": "viewer"},
    )

    assert response.status_code == 409


def test_invalid_role_returns_422(client):
    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        "/api/v1/admin/users/200/role",
        json={"role": "root"},
    )

    assert response.status_code == 422



def test_admin_cannot_deactivate_privileged_account(
    client,
    test_db,
):
    target = add_target_user(test_db, "super_admin")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("admin")
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/status",
        json={"is_active": False},
    )

    assert response.status_code == 403

    test_db.refresh(target)
    assert target.is_active is True


def test_super_admin_can_deactivate_normal_user(
    client,
    test_db,
    monkeypatch,
):
    target = add_target_user(test_db, "viewer")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    monkeypatch.setattr(
        "app.api.admin.record_audit_event",
        lambda **kwargs: None,
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/status",
        json={"is_active": False},
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_last_super_admin_cannot_be_deactivated(
    client,
    test_db,
):
    target = add_target_user(test_db, "super_admin")

    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        f"/api/v1/admin/users/{target.id}/status",
        json={"is_active": False},
    )

    assert response.status_code == 409

    test_db.refresh(target)
    assert target.is_active is True


def test_admin_cannot_deactivate_own_account(client):
    app.dependency_overrides[get_current_user] = (
        lambda: make_user("admin")
    )

    response = client.patch(
        "/api/v1/admin/users/100/status",
        json={"is_active": False},
    )

    assert response.status_code == 403


def test_missing_user_status_returns_404(client):
    app.dependency_overrides[get_current_user] = (
        lambda: make_user("super_admin")
    )

    response = client.patch(
        "/api/v1/admin/users/999/status",
        json={"is_active": False},
    )

    assert response.status_code == 404
