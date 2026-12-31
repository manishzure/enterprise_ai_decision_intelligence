from decimal import Decimal

from sqlalchemy import text

from app.database.session import SessionLocal

from app.analytics.claims_analytics import (
    get_executive_summary,
    get_quarterly_trends,
    get_regional_analytics,
    get_rejection_reason_analytics,
    get_policy_version_comparison,
    get_policy_change_outcomes
)


def get_organization_id(db):

    query = text("""
        SELECT id
        FROM organizations
        WHERE slug = :slug
    """)

    result = db.execute(
        query,
        {"slug": "aarohan-insurance"}
    ).scalar_one_or_none()

    assert result is not None, "Test organization not found"

    return result


def test_executive_summary():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_executive_summary(
            db, organization_id
        )

        assert result is not None
        assert result["total_claims"] == 90
        assert result["approved_claims"] == 53
        assert result["rejected_claims"] == 33
        assert result["pending_claims"] == 4
        assert result["decided_claims"] == 86
        assert result["rejection_rate"] == Decimal("38.37")


def test_quarterly_trends():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_quarterly_trends(
            db, organization_id
        )

        assert len(result) == 6

        assert result[0]["rejection_rate"] == Decimal("21.43")
        assert result[3]["rejection_rate"] == Decimal("53.33")


def test_regional_analytics():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_regional_analytics(
            db, organization_id
        )

        assert len(result) == 5

        region_names = {
            row["region_name"] for row in result
        }

        assert region_names == {
            "Pune",
            "Mumbai",
            "Bangalore",
            "Delhi",
            "Hyderabad"
        }


def test_rejection_reason_analytics():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_rejection_reason_analytics(
            db, organization_id
        )

        assert len(result) == 6

        total_rejections = sum(
            row["rejected_claims"] for row in result
        )

        assert total_rejections == 33


def test_policy_version_comparison():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_policy_version_comparison(
            db, organization_id
        )

        assert len(result) == 2

        version_1 = next(
            row for row in result
            if row["version_number"] == 1
        )

        version_2 = next(
            row for row in result
            if row["version_number"] == 2
        )

        assert version_1["rejected_claims"] == 9
        assert version_2["rejected_claims"] == 24

        assert version_1["rejection_rate"] == Decimal("21.43")
        assert version_2["rejection_rate"] == Decimal("54.55")


def test_policy_change_outcomes():

    with SessionLocal() as db:

        organization_id = get_organization_id(db)

        result = get_policy_change_outcomes(
            db, organization_id
        )

        assert len(result) == 5

        policy_numbers = {
            row["policy_number"] for row in result
        }

        assert policy_numbers == {
            "AAR-POL-0002",
            "AAR-POL-0005",
            "AAR-POL-0008",
            "AAR-POL-0011",
            "AAR-POL-0014"
        }


def test_executive_summary_for_invalid_organization():

    with SessionLocal() as db:

        result = get_executive_summary(
            db,
            organization_id=-999
        )

        assert result is None


