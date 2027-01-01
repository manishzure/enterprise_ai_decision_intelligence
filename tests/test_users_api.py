
from types import SimpleNamespace

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.api.dependencies import get_current_user
from app.database.session import SessionLocal
from app.database.models.organization import Organization
from app.database.models.user import User


client = TestClient(app)


@pytest.fixture(scope="module")
def organization_id():

    with SessionLocal() as db:

        organization = db.execute(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        ).scalar_one()

        return organization.id


def authenticate_as(
    monkeypatch,
    role,
    organization_id,
    user_id=None
):

    # Audit logs require a real user ID because of the
    # foreign key constraint on audit_logs.user_id.
    if user_id is None and role == "admin":

        with SessionLocal() as db:

            existing_user = db.execute(
                select(User).where(
                    User.organization_id == organization_id
                ).order_by(User.id).limit(1)
            ).scalar_one()

            user_id = existing_user.id

    elif user_id is None:

        user_id = 999999

    mock_user = SimpleNamespace(
        id=user_id,
        organization_id=organization_id,
        role=role
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: mock_user
    )

    return user_id


# 1. Admin can list organization users.
def test_admin_can_list_organization_users(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id
    )

    response = client.get("/api/v1/users/")

    assert response.status_code == 200

    users = response.json()

    assert len(users) >= 1

    for user in users:
        assert user["organization_id"] == organization_id

        # Password hash must never be exposed.
        assert "hashed_password" not in user
        assert "password" not in user


# 2. Analyst cannot list organization users.
def test_analyst_cannot_list_users(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "analyst",
        organization_id
    )

    response = client.get("/api/v1/users/")

    assert response.status_code == 403


# 3. Viewer cannot list organization users.
def test_viewer_cannot_list_users(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "viewer",
        organization_id
    )

    response = client.get("/api/v1/users/")

    assert response.status_code == 403


# 4. Request without JWT is rejected.
def test_users_api_without_token():

    response = client.get("/api/v1/users/")

    assert response.status_code == 401




# 5. Admin can update a user's role.
def test_admin_can_update_user_role(
    monkeypatch,
    organization_id
):

    admin_id = authenticate_as(
        monkeypatch,
        "admin",
        organization_id
    )

    with SessionLocal() as db:

        target_user = db.execute(
            select(User).where(
                User.organization_id == organization_id,
                User.id != admin_id
            ).order_by(User.id).limit(1)
        ).scalar_one()

        target_user_id = target_user.id
        original_role = target_user.role

    try:

        response = client.patch(
            f"/api/v1/users/{target_user_id}/role",
            json={"role": "analyst"}
        )

        assert response.status_code == 200
        assert response.json()["role"] == "analyst"

    finally:

        # Restore the original database role.
        with SessionLocal() as db:

            target_user = db.get(User, target_user_id)

            if target_user is not None:
                target_user.role = original_role
                db.commit()


# 6. Analyst cannot update user roles.
def test_analyst_cannot_update_user_role(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "analyst",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/role",
        json={"role": "admin"}
    )

    assert response.status_code == 403


# 7. Viewer cannot update user roles.
def test_viewer_cannot_update_user_role(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "viewer",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/role",
        json={"role": "analyst"}
    )

    assert response.status_code == 403


# 8. Admin cannot modify a user from another organization.
def test_admin_cannot_update_external_user(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id,
        user_id=888888
    )

    response = client.patch(
        "/api/v1/users/999999/role",
        json={"role": "analyst"}
    )

    assert response.status_code == 404

    data = response.json()

    assert data["detail"]["error"] == "USER_NOT_FOUND"


# 9. Admin cannot change their own role.
def test_admin_cannot_change_own_role(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id,
        user_id=1
    )

    response = client.patch(
        "/api/v1/users/1/role",
        json={"role": "viewer"}
    )

    assert response.status_code == 400


# 10. Invalid role is rejected.
def test_invalid_user_role(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/role",
        json={"role": "superadmin"}
    )

    assert response.status_code == 422





# 11. Admin can deactivate a user.
def test_admin_can_deactivate_user(
    monkeypatch,
    organization_id
):

    admin_id = authenticate_as(
        monkeypatch,
        "admin",
        organization_id
    )

    with SessionLocal() as db:

        target_user = db.execute(
            select(User).where(
                User.organization_id == organization_id,
                User.id != admin_id,
                User.role != "admin",
                User.is_active.is_(True)
            ).order_by(User.id).limit(1)
        ).scalar_one()

        target_user_id = target_user.id
        original_status = target_user.is_active

    try:

        response = client.patch(
            f"/api/v1/users/{target_user_id}/status",
            json={"is_active": False}
        )

        assert response.status_code == 200
        assert response.json()["is_active"] is False

    finally:

        # Restore the original database status.
        with SessionLocal() as db:

            target_user = db.get(User, target_user_id)

            if target_user is not None:
                target_user.is_active = original_status
                db.commit()


# 12. Analyst cannot change user status.
def test_analyst_cannot_update_user_status(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "analyst",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/status",
        json={"is_active": False}
    )

    assert response.status_code == 403


# 13. Viewer cannot change user status.
def test_viewer_cannot_update_user_status(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "viewer",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/status",
        json={"is_active": False}
    )

    assert response.status_code == 403


# 14. Admin cannot deactivate a user from another organization.
def test_admin_cannot_deactivate_external_user(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id,
        user_id=888888
    )

    response = client.patch(
        "/api/v1/users/999999/status",
        json={"is_active": False}
    )

    assert response.status_code == 404

    assert (
        response.json()["detail"]["error"]
        == "USER_NOT_FOUND"
    )


# 15. Admin cannot deactivate their own account.
def test_admin_cannot_deactivate_own_account(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id,
        user_id=1
    )

    response = client.patch(
        "/api/v1/users/1/status",
        json={"is_active": False}
    )

    assert response.status_code == 400

    assert (
        response.json()["detail"]["error"]
        == "SELF_DEACTIVATION_NOT_ALLOWED"
    )


# 16. Invalid status value is rejected.
def test_invalid_user_status(
    monkeypatch,
    organization_id
):

    authenticate_as(
        monkeypatch,
        "admin",
        organization_id
    )

    response = client.patch(
        "/api/v1/users/1/status",
        json={"is_active": "not-a-boolean"}
    )

    assert response.status_code == 422


