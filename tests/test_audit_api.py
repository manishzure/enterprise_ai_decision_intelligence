
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.api.dependencies import get_current_user
from app.database.session import SessionLocal
from app.database.models.organization import Organization
from app.database.models.audit_log import AuditLog


# --------------------------------------------------
# Test client
# --------------------------------------------------

@pytest.fixture
def client():
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=1,
        organization_id=1,
        role="admin"
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_current_user, None)


# --------------------------------------------------
# Organization fixture
# --------------------------------------------------

@pytest.fixture(scope="module")
def organization_id():
    db = SessionLocal()

    try:
        organization = db.execute(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        ).scalar_one()

        return organization.id

    finally:
        db.close()


# --------------------------------------------------
# Create temporary audit records for testing
# --------------------------------------------------

@pytest.fixture
def audit_test_action(organization_id):
    action = f"AUDIT_API_TEST_{uuid.uuid4().hex[:12]}"

    db = SessionLocal()

    try:
        test_logs = [
            AuditLog(
                organization_id=organization_id,
                user_id=None,
                action=action,
                resource_type="USER",
                resource_id=None,
                details={"test_record": number}
            )
            for number in range(1, 4)
        ]

        db.add_all(test_logs)
        db.commit()

        yield action

    finally:
        db.query(AuditLog).filter(
            AuditLog.organization_id == organization_id,
            AuditLog.action == action
        ).delete(synchronize_session=False)

        db.commit()
        db.close()


# --------------------------------------------------
# 1. Admin can access audit logs
# --------------------------------------------------

def test_admin_can_access_audit_logs(client):
    response = client.get("/api/v1/audit-logs/")

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "limit" in data
    assert "total_pages" in data


# --------------------------------------------------
# 2. Analyst cannot access audit logs
# --------------------------------------------------

def test_analyst_cannot_access_audit_logs(client):
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=2,
        organization_id=1,
        role="analyst"
    )

    response = client.get("/api/v1/audit-logs/")

    assert response.status_code == 403
    assert response.json()["detail"]["error"] == "INSUFFICIENT_PERMISSIONS"


# --------------------------------------------------
# 3. Viewer cannot access audit logs
# --------------------------------------------------

def test_viewer_cannot_access_audit_logs(client):
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=3,
        organization_id=1,
        role="viewer"
    )

    response = client.get("/api/v1/audit-logs/")

    assert response.status_code == 403
    assert response.json()["detail"]["error"] == "INSUFFICIENT_PERMISSIONS"


# --------------------------------------------------
# 4. Action filter works correctly
# --------------------------------------------------

def test_audit_logs_action_filter(client, audit_test_action):
    response = client.get(
        "/api/v1/audit-logs/",
        params={"action": audit_test_action}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3

    for item in data["items"]:
        assert item["action"] == audit_test_action


# --------------------------------------------------
# 5. Pagination works correctly
# --------------------------------------------------

def test_audit_logs_pagination(client, audit_test_action):
    first_response = client.get(
        "/api/v1/audit-logs/",
        params={
            "action": audit_test_action,
            "page": 1,
            "limit": 1
        }
    )

    second_response = client.get(
        "/api/v1/audit-logs/",
        params={
            "action": audit_test_action,
            "page": 2,
            "limit": 1
        }
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_data = first_response.json()
    second_data = second_response.json()

    assert first_data["total"] == 3
    assert first_data["total_pages"] == 3

    assert len(first_data["items"]) == 1
    assert len(second_data["items"]) == 1

    assert (
        first_data["items"][0]["id"]
        != second_data["items"][0]["id"]
    )


# --------------------------------------------------
# 6. Date filtering works correctly
# --------------------------------------------------

def test_audit_logs_date_filter(client, audit_test_action):
    start_date = (
        datetime.now(timezone.utc) - timedelta(days=1)
    ).isoformat()

    end_date = (
        datetime.now(timezone.utc) + timedelta(days=1)
    ).isoformat()

    response = client.get(
        "/api/v1/audit-logs/",
        params={
            "action": audit_test_action,
            "start_date": start_date,
            "end_date": end_date
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3


# --------------------------------------------------
# 7. Invalid date range returns HTTP 422
# --------------------------------------------------

def test_audit_logs_invalid_date_range(client):
    response = client.get(
        "/api/v1/audit-logs/",
        params={
            "start_date": "2026-12-31T23:00:00+05:30",
            "end_date": "2026-12-31T10:00:00+05:30"
        }
    )

    assert response.status_code == 422

    assert (
        response.json()["detail"]["error"]
        == "INVALID_DATE_RANGE"
    )


# --------------------------------------------------
# 8. Organization scoping
# --------------------------------------------------

def test_audit_logs_are_scoped_to_current_organization(
    client,
    organization_id
):
    response = client.get("/api/v1/audit-logs/")

    assert response.status_code == 200

    data = response.json()

    for item in data["items"]:
        assert item["organization_id"] == organization_id
