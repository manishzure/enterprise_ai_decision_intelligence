from sqlalchemy import text
from sqlalchemy.orm import Session


def get_executive_summary(
    db: Session,
    organization_id: int
) -> dict | None:
    """
    Retrieve executive-level claim analytics for an organization.

    Args:
        db: Active SQLAlchemy database session.
        organization_id: ID of the organization.

    Returns:
        Dictionary containing executive claim metrics,
        or None if no matching organization is found.
    """

    query = text("""
        SELECT
            organization_id,
            organization_name,
            total_claims,
            approved_claims,
            rejected_claims,
            pending_claims,
            decided_claims,
            rejection_rate,
            total_claim_amount,
            rejected_claim_amount,
            latest_submission_date

        FROM vw_executive_claim_analytics

        WHERE organization_id = :organization_id
    """)

    result = db.execute(
        query,
        {
            "organization_id": organization_id
        }
    )

    row = result.mappings().first()

    if row is None:
        return None

    return dict(row)



def _fetch_analytics_rows(
    db: Session,
    query,
    organization_id: int
) -> list[dict]:
    """
    Execute an organization-filtered analytics query
    and return the results as a list of dictionaries.
    """

    result = db.execute(
        query,
        {"organization_id": organization_id}
    )

    rows = result.mappings().all()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 1. Quarterly Claim Rejection Trends
# --------------------------------------------------

def get_quarterly_trends(
    db: Session,
    organization_id: int
) -> list[dict]:

    query = text("""
        SELECT *
        FROM vw_quarterly_claim_rejection_trends
        WHERE organization_id = :organization_id
        ORDER BY quarter
    """)

    return _fetch_analytics_rows(
        db, query, organization_id
    )


# --------------------------------------------------
# 2. Regional Claim Rejection Analytics
# --------------------------------------------------

def get_regional_analytics(
    db: Session,
    organization_id: int
) -> list[dict]:

    query = text("""
        SELECT *
        FROM vw_regional_claim_rejection_analytics
        WHERE organization_id = :organization_id
    """)

    return _fetch_analytics_rows(
        db, query, organization_id
    )


# --------------------------------------------------
# 3. Rejection Reason Analytics
# --------------------------------------------------

def get_rejection_reason_analytics(
    db: Session,
    organization_id: int
) -> list[dict]:

    query = text("""
        SELECT *
        FROM vw_rejection_reason_analytics
        WHERE organization_id = :organization_id
    """)

    return _fetch_analytics_rows(
        db, query, organization_id
    )


# --------------------------------------------------
# 4. Policy Version Comparison
# --------------------------------------------------

def get_policy_version_comparison(
    db: Session,
    organization_id: int
) -> list[dict]:

    query = text("""
        SELECT *
        FROM vw_policy_version_comparison
        WHERE organization_id = :organization_id
    """)

    return _fetch_analytics_rows(
        db, query, organization_id
    )


# --------------------------------------------------
# 5. Policy Change Claim Outcomes
# --------------------------------------------------

def get_policy_change_outcomes(
    db: Session,
    organization_id: int
) -> list[dict]:

    query = text("""
        SELECT *
        FROM vw_policy_change_claim_outcomes
        WHERE organization_id = :organization_id
    """)

    return _fetch_analytics_rows(
        db, query, organization_id
    )