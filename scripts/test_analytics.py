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


def test_all_analytics():

    db = SessionLocal()

    try:

        # -----------------------------------------
        # Step 1: Find organization
        # -----------------------------------------

        organization_query = text("""
            SELECT id, name
            FROM organizations
            WHERE slug = :slug
        """)

        organization = db.execute(
            organization_query,
            {"slug": "aarohan-insurance"}
        ).mappings().first()

        if organization is None:
            raise ValueError("Organization not found!")

        organization_id = organization["id"]

        print("\nOrganization:", organization["name"])
        print("Organization ID:", organization_id)

        # -----------------------------------------
        # Step 2: Executive Summary
        # -----------------------------------------

        print("\n========== 1. EXECUTIVE SUMMARY ==========")

        executive = get_executive_summary(
            db, organization_id
        )

        print(executive)

        assert executive is not None
        assert executive["total_claims"] == 90
        assert executive["approved_claims"] == 53
        assert executive["rejected_claims"] == 33
        assert executive["pending_claims"] == 4

        # -----------------------------------------
        # Step 3: Quarterly Trends
        # -----------------------------------------

        print("\n========== 2. QUARTERLY TRENDS ==========")

        quarterly = get_quarterly_trends(
            db, organization_id
        )

        for row in quarterly:
            print(row)

        assert len(quarterly) == 6

        # -----------------------------------------
        # Step 4: Regional Analytics
        # -----------------------------------------

        print("\n========== 3. REGIONAL ANALYTICS ==========")

        regional = get_regional_analytics(
            db, organization_id
        )

        for row in regional:
            print(row)

        assert len(regional) == 5

        # -----------------------------------------
        # Step 5: Rejection Reasons
        # -----------------------------------------

        print("\n========== 4. REJECTION REASONS ==========")

        rejection_reasons = get_rejection_reason_analytics(
            db, organization_id
        )

        for row in rejection_reasons:
            print(row)

        assert len(rejection_reasons) == 6

        # -----------------------------------------
        # Step 6: Policy Version Comparison
        # -----------------------------------------

        print("\n========== 5. POLICY VERSION COMPARISON ==========")

        policy_versions = get_policy_version_comparison(
            db, organization_id
        )

        for row in policy_versions:
            print(row)

        assert len(policy_versions) == 2

        # -----------------------------------------
        # Step 7: Policy Change Outcomes
        # -----------------------------------------

        print("\n========== 6. POLICY CHANGE OUTCOMES ==========")

        policy_changes = get_policy_change_outcomes(
            db, organization_id
        )

        for row in policy_changes:
            print(row)

        assert len(policy_changes) == 5

        # -----------------------------------------
        # Step 8: Final Result
        # -----------------------------------------

        print("\n============================================")
        print("ALL SIX ANALYTICS TESTS PASSED SUCCESSFULLY!")
        print("============================================")

    except Exception as error:

        print("\nANALYTICS TEST FAILED!")
        print("Error:", error)

        raise

    finally:

        db.close()


if __name__ == "__main__":
    test_all_analytics()