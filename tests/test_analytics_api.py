
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.database.session import SessionLocal
from app.database.models.organization import Organization
from app.database.models.user import User

from app.core.security import create_access_token


client = TestClient(app)


# Get organization ID dynamically.
@pytest.fixture(scope="module")
def organization_id():

    with SessionLocal() as db:

        organization = db.execute(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        ).scalar_one()

        return organization.id


# Get an active user and generate JWT authentication headers.
@pytest.fixture(scope="module")
def auth_headers(organization_id):

    with SessionLocal() as db:

        user = db.execute(
            select(User).where(
                User.organization_id == organization_id,
                User.is_active.is_(True)
            ).order_by(User.id).limit(1)
        ).scalar_one_or_none()

        assert user is not None, (
            "An active test user must exist in the organization."
        )

        token = create_access_token(
            user_id=user.id,
            organization_id=user.organization_id,
            role=user.role
        )

    return {
        "Authorization": f"Bearer {token}"
    }


# 1. Test executive summary.
def test_executive_summary_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/executive-summary",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_claims"] == 90
    assert data["approved_claims"] == 53
    assert data["rejected_claims"] == 33
    assert data["pending_claims"] == 4
    assert data["decided_claims"] == 86


# 2. Test quarterly trends.
def test_quarterly_trends_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/quarterly-trends",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 6


# 3. Test regional analytics.
def test_regional_analytics_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/regional",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 5


# 4. Test rejection reasons.
def test_rejection_reasons_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/rejection-reasons",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 6


# 5. Test policy versions.
def test_policy_versions_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/policy-versions",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


# 6. Test policy changes.
def test_policy_changes_api(auth_headers):

    response = client.get(
        "/api/v1/analytics/policy-changes",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 5


# 7. Test analytics without authentication.
def test_analytics_without_token():

    response = client.get(
        "/api/v1/analytics/executive-summary"
    )

    assert response.status_code == 401


# 8. Test analytics with invalid token.
def test_analytics_with_invalid_token():

    response = client.get(
        "/api/v1/analytics/executive-summary",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


# 9. Test that client cannot override organization scope.
def test_client_cannot_override_organization(
    auth_headers,
    organization_id
):

    response = client.get(
        "/api/v1/analytics/executive-summary",
        params={"organization_id": 9999},
        headers=auth_headers
    )

    # The supplied query parameter does not determine tenant scope.
    assert response.status_code == 200

    data = response.json()

    assert data["organization_id"] == organization_id
