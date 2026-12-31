
from types import SimpleNamespace

import pytest

from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient

from app.api.dependencies import (
    get_current_user,
    require_roles
)


def create_test_client(user_role: str):

    app = FastAPI()

    # Mock authenticated user for authorization tests.
    app.dependency_overrides[get_current_user] = (
        lambda: SimpleNamespace(role=user_role)
    )

    # Admin-only endpoint.
    @app.get("/admin")
    def admin_endpoint(
        current_user=Depends(require_roles("admin"))
    ):
        return {
            "message": "Admin access granted"
        }

    # Analyst and admin endpoint.
    @app.get("/analyst")
    def analyst_endpoint(
        current_user=Depends(
            require_roles("admin", "analyst")
        )
    ):
        return {
            "message": "Analytics access granted"
        }

    # Read-only endpoint accessible to all roles.
    @app.get("/viewer")
    def viewer_endpoint(
        current_user=Depends(
            require_roles("admin", "analyst", "viewer")
        )
    ):
        return {
            "message": "Read-only access granted"
        }

    return TestClient(app)


def test_admin_can_access_admin_endpoint():

    client = create_test_client("admin")

    response = client.get("/admin")

    assert response.status_code == 200


def test_analyst_cannot_access_admin_endpoint():

    client = create_test_client("analyst")

    response = client.get("/admin")

    assert response.status_code == 403


def test_viewer_cannot_access_admin_endpoint():

    client = create_test_client("viewer")

    response = client.get("/admin")

    assert response.status_code == 403


def test_analyst_can_access_analytics_endpoint():

    client = create_test_client("analyst")

    response = client.get("/analyst")

    assert response.status_code == 200


def test_viewer_cannot_access_analyst_endpoint():

    client = create_test_client("viewer")

    response = client.get("/analyst")

    assert response.status_code == 403


def test_all_roles_can_access_read_only_endpoint():

    for role in ["admin", "analyst", "viewer"]:

        client = create_test_client(role)

        response = client.get("/viewer")

        assert response.status_code == 200


def test_invalid_role_configuration():

    with pytest.raises(ValueError):
        require_roles("superadmin")


def test_empty_role_configuration():

    with pytest.raises(ValueError):
        require_roles()
