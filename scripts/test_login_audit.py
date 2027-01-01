
import uuid

from sqlalchemy import select

from fastapi.testclient import TestClient

from app.main import app
from app.database.session import SessionLocal
from app.database.models.organization import Organization
from app.database.models.audit_log import AuditLog


client = TestClient(app)


def test_login_audit():

    # Get organization.
    with SessionLocal() as db:
        organization = db.execute(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        ).scalar_one()

        organization_id = organization.id

    # Register a unique user.
    email = f"login_audit_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "organization_id": organization_id,
            "full_name": "Login Audit Test",
            "email": email,
            "password": password
        }
    )

    assert registration.status_code == 201

    user_id = registration.json()["id"]

    # Test successful login.
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "organization_id": organization_id,
            "email": email,
            "password": password
        }
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()

    # Verify successful login audit.
    with SessionLocal() as db:

        audit = db.execute(
            select(AuditLog).where(
                AuditLog.organization_id == organization_id,
                AuditLog.user_id == user_id,
                AuditLog.action == "LOGIN_SUCCESS"
            )
        ).scalar_one_or_none()

        assert audit is not None
        assert audit.resource_type == "USER"
        assert audit.resource_id == str(user_id)
        assert audit.details["role"] == "viewer"

    print("Successful login audit test passed!")


if __name__ == "__main__":
    test_login_audit()



