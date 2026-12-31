
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ExecutiveSummaryResponse(BaseModel):
    organization_id: int
    organization_name: str

    total_claims: int
    approved_claims: int
    rejected_claims: int
    pending_claims: int
    decided_claims: int

    rejection_rate: Decimal

    total_claim_amount: Decimal
    rejected_claim_amount: Decimal

    latest_submission_date: date | None

    model_config = ConfigDict(from_attributes=True)
