
import uuid
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.database.session import SessionLocal
from app.database.models.organization import Organization
from app.database.models.audit_log import AuditLog
from app.database.models.user import User

# Create FastAPI test client
client = TestClient(app)

# Get organization ID dynamically from PostgreSQL
@pytest.fixture(scope="module")
def organization_id():

    with SessionLocal() as db:

        organization = db.execute(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        ).scalar_one()

        return organization.id

def test_user_registration_creates_audit_log(organization_id):
    """
    Verify that successful user registration creates
    a corresponding audit record.
    """

    # Generate a unique email so repeated test runs do not conflict.
    email = f"audit_test_{uuid.uuid4().hex[:8]}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "organization_id": organization_id,
            "full_name": "Audit Test User",
            "email": email,
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    user_id = response.json()["id"]

    # Verify audit record in PostgreSQL.
    with SessionLocal() as db:

        audit_log = db.execute(
            select(AuditLog).where(
                AuditLog.organization_id == organization_id,
                AuditLog.action == "USER_REGISTERED",
                AuditLog.resource_id == str(user_id)
            )
        ).scalar_one_or_none()

        assert audit_log is not None
        assert audit_log.user_id == user_id
        assert audit_log.resource_type == "USER"

        assert audit_log.details["email"] == email
        assert audit_log.details["role"] == "viewer"

        # Ensure sensitive information is not recorded.
        assert "password" not in audit_log.details
        assert "hashed_password" not in audit_log.details


def test_failed_login_creates_audit_log(organization_id):

    email = f"failed_login_{uuid.uuid4().hex[:8]}@example.com"

    # Register a test user.
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "organization_id": organization_id,
            "full_name": "Failed Login Test",
            "email": email,
            "password": "TestPassword123!"
        }
    )

    assert registration.status_code == 201

    user_id = registration.json()["id"]

    # Attempt login with incorrect password.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "organization_id": organization_id,
            "email": email,
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401

    # Verify failed login audit record.
    with SessionLocal() as db:

        audit_log = db.execute(
            select(AuditLog).where(
                AuditLog.organization_id == organization_id,
                AuditLog.user_id == user_id,
                AuditLog.action == "LOGIN_FAILED"
            )
        ).scalar_one_or_none()

        assert audit_log is not None
        assert audit_log.resource_type == "USER"
        assert audit_log.resource_id == str(user_id)
        assert audit_log.details["reason"] == "INVALID_CREDENTIALS"

        # Credentials must never be stored.
        assert "password" not in audit_log.details
        assert "hashed_password" not in audit_log.details
        assert "access_token" not in audit_log.details


def test_inactive_user_login_creates_audit_log(organization_id):

    email = f"inactive_login_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"

    # Register a test user.
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "organization_id": organization_id,
            "full_name": "Inactive Login Test",
            "email": email,
            "password": password
        }
    )

    assert registration.status_code == 201

    user_id = registration.json()["id"]

    # Deactivate the user directly in the database.
    with SessionLocal() as db:

        user = db.get(User, user_id)

        assert user is not None

        user.is_active = False
        db.commit()

    # Attempt login with correct password.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "organization_id": organization_id,
            "email": email,
            "password": password
        }
    )

    assert response.status_code == 403

    # Verify failed login audit record.
    with SessionLocal() as db:

        audit_log = db.execute(
            select(AuditLog).where(
                AuditLog.organization_id == organization_id,
                AuditLog.user_id == user_id,
                AuditLog.action == "LOGIN_FAILED"
            )
        ).scalar_one_or_none()

        assert audit_log is not None
        assert audit_log.resource_id == str(user_id)
        assert audit_log.details["reason"] == "USER_INACTIVE"



def test_unknown_user_login_creates_audit_log(organization_id):

    email = f"unknown_{uuid.uuid4().hex[:8]}@example.com"

    # Attempt login with an email that is not registered.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "organization_id": organization_id,
            "email": email,
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401

    # Verify failed login audit record.
    with SessionLocal() as db:

        audit_log = db.execute(
            select(AuditLog).where(
                AuditLog.organization_id == organization_id,
                AuditLog.action == "LOGIN_FAILED",
                AuditLog.user_id.is_(None),
                AuditLog.resource_id.is_(None)
            ).order_by(AuditLog.created_at.desc())
        ).scalars().first()

        assert audit_log is not None
        assert audit_log.resource_type == "USER"
        assert audit_log.details["reason"] == "INVALID_CREDENTIALS"

        # Do not expose the submitted email or password.
        assert email not in str(audit_log.details)
        assert "password" not in audit_log.details