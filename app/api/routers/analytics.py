
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.database.models.user import User

from app.api.dependencies import get_current_user

from app.schemas.analytics import ExecutiveSummaryResponse

from app.analytics.claims_analytics import (
    get_executive_summary,
    get_quarterly_trends,
    get_regional_analytics,
    get_rejection_reason_analytics,
    get_policy_version_comparison,
    get_policy_change_outcomes
)


# Create analytics router
router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Analytics"]
)


# 1. Executive summary API
@router.get(
    "/executive-summary",
    response_model=ExecutiveSummaryResponse
)
def executive_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Organization ID comes from the authenticated database user.
    organization_id = current_user.organization_id

    result = get_executive_summary(
        db,
        organization_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "ANALYTICS_NOT_FOUND",
                "message": "Executive analytics data not found."
            }
        )

    return result


# 2. Quarterly trends API
@router.get("/quarterly-trends")
def quarterly_trends(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user.organization_id

    return get_quarterly_trends(
        db,
        organization_id
    )


# 3. Regional analytics API
@router.get("/regional")
def regional_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user.organization_id

    return get_regional_analytics(
        db,
        organization_id
    )


# 4. Rejection reasons API
@router.get("/rejection-reasons")
def rejection_reasons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user.organization_id

    return get_rejection_reason_analytics(
        db,
        organization_id
    )


# 5. Policy version comparison API
@router.get("/policy-versions")
def policy_versions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user.organization_id

    return get_policy_version_comparison(
        db,
        organization_id
    )


# 6. Policy change outcomes API
@router.get("/policy-changes")
def policy_changes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user.organization_id

    return get_policy_change_outcomes(
        db,
        organization_id
    )
