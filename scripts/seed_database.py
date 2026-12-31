from sqlalchemy import select
from datetime import date,datetime,timedelta, timezone, time
from decimal import Decimal

from app.database.session import SessionLocal
from app.database.models import Organization, Region, Customer, Policy, PolicyVersion, RejectionReason, PolicyChange,  Claim,ClaimEvent,ClaimRejectionReason


def seed_organization_and_regions():

    with SessionLocal.begin() as db:

        # ---------------------------------
        # 1. Create organization
        # ---------------------------------

        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:

            organization = Organization(
                name="Aarohan General Insurance",
                slug="aarohan-insurance",
                industry="insurance",
                is_active=True
            )

            db.add(organization)
            db.flush()

            print("Organization created successfully!")

        else:
            print("Organization already exists. Skipping.")

        # ---------------------------------
        # 2. Create regions
        # ---------------------------------

        regions = [
            {
                "name": "Pune",
                "code": "PUN",
                "description": "Pune regional insurance operations"
            },
            {
                "name": "Mumbai",
                "code": "MUM",
                "description": "Mumbai regional insurance operations"
            },
            {
                "name": "Bangalore",
                "code": "BLR",
                "description": "Bangalore regional insurance operations"
            },
            {
                "name": "Delhi",
                "code": "DEL",
                "description": "Delhi regional insurance operations"
            },
            {
                "name": "Hyderabad",
                "code": "HYD",
                "description": "Hyderabad regional insurance operations"
            }
        ]

        for region_data in regions:

            existing_region = db.scalar(
                select(Region).where(
                    Region.organization_id == organization.id,
                    Region.code == region_data["code"]
                )
            )

            if existing_region is None:

                region = Region(
                    organization_id=organization.id,
                    name=region_data["name"],
                    code=region_data["code"],
                    description=region_data["description"]
                )

                db.add(region)

                print(
                    f"Region created: {region_data['name']}"
                )

            else:

                print(
                    f"Region already exists: {region_data['name']}"
                )

    print("\nOrganization and region seeding completed!")


def seed_customers():

    with SessionLocal.begin() as db:

        # Find our organization
        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:
            raise ValueError("Organization not found. Seed it first.")

        # Sample customers: 3 per region
        customer_data = [
            # Pune
            ("PUN", "AAR-PUN-001", "Rahul Sharma", "rahul@example.com", "9000000001"),
            ("PUN", "AAR-PUN-002", "Priya Patil", "priya@example.com", "9000000002"),
            ("PUN", "AAR-PUN-003", "Amit Deshmukh", "amit@example.com", "9000000003"),

            # Mumbai
            ("MUM", "AAR-MUM-001", "Sneha Mehta", "sneha@example.com", "9000000004"),
            ("MUM", "AAR-MUM-002", "Rohan Shah", "rohan@example.com", "9000000005"),
            ("MUM", "AAR-MUM-003", "Neha Joshi", "neha@example.com", "9000000006"),

            # Bangalore
            ("BLR", "AAR-BLR-001", "Arjun Rao", "arjun@example.com", "9000000007"),
            ("BLR", "AAR-BLR-002", "Kavya Reddy", "kavya@example.com", "9000000008"),
            ("BLR", "AAR-BLR-003", "Vikram Nair", "vikram@example.com", "9000000009"),

            # Delhi
            ("DEL", "AAR-DEL-001", "Ananya Verma", "ananya@example.com", "9000000010"),
            ("DEL", "AAR-DEL-002", "Karan Malhotra", "karan@example.com", "9000000011"),
            ("DEL", "AAR-DEL-003", "Pooja Singh", "pooja@example.com", "9000000012"),

            # Hyderabad
            ("HYD", "AAR-HYD-001", "Sai Kumar", "sai@example.com", "9000000013"),
            ("HYD", "AAR-HYD-002", "Divya Reddy", "divya@example.com", "9000000014"),
            ("HYD", "AAR-HYD-003", "Aditya Rao", "aditya@example.com", "9000000015"),
        ]

        for region_code, reference, name, email, phone in customer_data:

            # Find the customer's region
            region = db.scalar(
                select(Region).where(
                    Region.organization_id == organization.id,
                    Region.code == region_code
                )
            )

            if region is None:
                raise ValueError(
                    f"Region {region_code} not found. Seed regions first."
                )

            # Check whether customer already exists
            existing_customer = db.scalar(
                select(Customer).where(
                    Customer.organization_id == organization.id,
                    Customer.customer_reference == reference
                )
            )

            if existing_customer is None:

                customer = Customer(
                    organization_id=organization.id,
                    region_id=region.id,
                    customer_reference=reference,
                    full_name=name,
                    email=email,
                    phone=phone,
                    is_active=True
                )

                db.add(customer)

                print(f"Customer created: {name} ({region.name})")

            else:
                print(f"Customer already exists: {reference}")

    print("\nCustomer seeding completed!")


from datetime import date
from decimal import Decimal


def seed_policies():

    with SessionLocal.begin() as db:

        # Find organization
        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:
            raise ValueError("Organization not found.")

        # Retrieve all customers
        customers = db.scalars(
            select(Customer).where(
                Customer.organization_id == organization.id
            ).order_by(Customer.id)
        ).all()

        if not customers:
            raise ValueError("No customers found. Seed customers first.")

        policy_types = [
            "health",
            "motor",
            "life",
            "property",
            "travel"
        ]

        for index, customer in enumerate(customers):

            policy_number = f"AAR-POL-{index + 1:04d}"

            # Check whether policy already exists
            policy = db.scalar(
                select(Policy).where(
                    Policy.organization_id == organization.id,
                    Policy.policy_number == policy_number
                )
            )

            if policy is None:

                policy = Policy(
                    organization_id=organization.id,
                    customer_id=customer.id,
                    policy_number=policy_number,
                    policy_type=policy_types[index % len(policy_types)],
                    status="active",
                    start_date=date(2024, 1, 1),
                    end_date=date(2027, 12, 31)
                )

                db.add(policy)
                db.flush()

                print(f"Policy created: {policy_number}")

            else:
                print(f"Policy already exists: {policy_number}")

            # ----------------------------------
            # Create policy versions
            # ----------------------------------

            version_data = [
                {
                    "version_number": 1,
                    "effective_from": date(2024, 1, 1),
                    "effective_to": date(2025, 6, 30),
                    "coverage_limit": Decimal("500000.00"),
                    "deductible": Decimal("5000.00"),
                    "waiting_period_days": 30,
                    "terms_text": (
                        "Original policy terms. "
                        "Standard coverage with a 30-day waiting period."
                    )
                },
                {
                    "version_number": 2,
                    "effective_from": date(2025, 7, 1),
                    "effective_to": None,
                    "coverage_limit": Decimal("600000.00"),
                    "deductible": Decimal("10000.00"),
                    "waiting_period_days": 60,
                    "terms_text": (
                        "Revised policy terms effective July 2025. "
                        "Coverage limit increased, deductible increased, "
                        "and waiting period extended to 60 days."
                    )
                }
            ]

            for version_info in version_data:

                existing_version = db.scalar(
                    select(PolicyVersion).where(
                        PolicyVersion.policy_id == policy.id,
                        PolicyVersion.version_number
                        == version_info["version_number"]
                    )
                )

                if existing_version is None:

                    version = PolicyVersion(
                        policy_id=policy.id,
                        **version_info
                    )

                    db.add(version)

                    print(
                        f"  Version {version_info['version_number']} "
                        f"created for {policy_number}"
                    )

                else:
                    print(
                        f"  Version {version_info['version_number']} "
                        f"already exists for {policy_number}"
                    )

    print("\nPolicy and policy-version seeding completed!")


def seed_rejection_reasons():

    rejection_reasons = [
        {
            "reason_code": "WAITING_PERIOD",
            "reason_name": "Waiting period not completed",
            "description": (
                "The claim was submitted before the policy's "
                "required waiting period was completed."
            )
        },
        {
            "reason_code": "MISSING_DOCUMENT",
            "reason_name": "Required documents missing",
            "description": (
                "The claimant did not provide all required "
                "supporting documents."
            )
        },
        {
            "reason_code": "POLICY_EXPIRED",
            "reason_name": "Policy expired",
            "description": (
                "The policy was expired on the relevant claim date."
            )
        },
        {
            "reason_code": "EXCLUDED_TREATMENT",
            "reason_name": "Treatment excluded",
            "description": (
                "The treatment or service is excluded under "
                "the policy terms and conditions."
            )
        },
        {
            "reason_code": "PRE_EXISTING_CONDITION",
            "reason_name": "Pre-existing condition not covered",
            "description": (
                "The claim relates to a pre-existing condition "
                "that is not covered under the applicable policy terms."
            )
        },
        {
            "reason_code": "COVERAGE_LIMIT",
            "reason_name": "Claim exceeds coverage limit",
            "description": (
                "The claimed amount exceeds the available "
                "coverage limit under the policy."
            )
        }
    ]

    with SessionLocal.begin() as db:

        # Find the organization
        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:
            raise ValueError("Organization not found. Seed organization first.")

        # Insert rejection reasons
        for reason_info in rejection_reasons:

            existing_reason = db.scalar(
                select(RejectionReason).where(
                    RejectionReason.organization_id == organization.id,
                    RejectionReason.reason_code
                    == reason_info["reason_code"]
                )
            )

            if existing_reason is None:

                reason = RejectionReason(
                    organization_id=organization.id,
                    **reason_info,
                    is_active=True
                )

                db.add(reason)

                print(
                    f"Rejection reason created: "
                    f"{reason_info['reason_code']}"
                )

            else:
                print(
                    f"Rejection reason already exists: "
                    f"{reason_info['reason_code']}"
                )

    print("\nRejection reason seeding completed!")

def seed_policy_changes():

    policy_change_data = [
        {
            "policy_number": "AAR-POL-0002",
            "change_type": "waiting_period",
            "change_summary": (
                "The waiting period was increased from 30 days "
                "to 60 days effective July 2025. "
                "Claims submitted before completing the revised "
                "waiting period may be rejected."
            ),
        },
        {
            "policy_number": "AAR-POL-0005",
            "change_type": "deductible",
            "change_summary": (
                "The policy deductible was increased from "
                "INR 5000 to INR 10000 effective July 2025."
            ),
        },
        {
            "policy_number": "AAR-POL-0008",
            "change_type": "coverage_limit",
            "change_summary": (
                "The maximum coverage limit was increased "
                "from INR 500000 to INR 600000 effective July 2025."
            ),
        },
        {
            "policy_number": "AAR-POL-0011",
            "change_type": "coverage_exclusion",
            "change_summary": (
                "Certain treatment exclusions were clarified "
                "in the revised policy terms effective July 2025."
            ),
        },
        {
            "policy_number": "AAR-POL-0014",
            "change_type": "documentation",
            "change_summary": (
                "Additional supporting documentation requirements "
                "were introduced for selected claim categories "
                "effective July 2025."
            ),
        },
    ]

    with SessionLocal.begin() as db:

        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:
            raise ValueError("Organization not found.")

        for change_info in policy_change_data:

            # Find the policy
            policy = db.scalar(
                select(Policy).where(
                    Policy.organization_id == organization.id,
                    Policy.policy_number == change_info["policy_number"]
                )
            )

            if policy is None:
                raise ValueError(
                    f"Policy not found: {change_info['policy_number']}"
                )

            # Find version 2 of this policy
            policy_version = db.scalar(
                select(PolicyVersion).where(
                    PolicyVersion.policy_id == policy.id,
                    PolicyVersion.version_number == 2
                )
            )

            if policy_version is None:
                raise ValueError(
                    f"Policy version 2 not found: "
                    f"{change_info['policy_number']}"
                )

            # Check whether this change already exists
            existing_change = db.scalar(
                select(PolicyChange).where(
                    PolicyChange.policy_version_id == policy_version.id,
                    PolicyChange.change_type == change_info["change_type"]
                )
            )

            if existing_change is not None:

                print(
                    f"Policy change already exists: "
                    f"{change_info['policy_number']} - "
                    f"{change_info['change_type']}"
                )

                continue

            policy_change = PolicyChange(
                policy_version_id=policy_version.id,
                change_type=change_info["change_type"],
                change_summary=change_info["change_summary"],
                changed_at=datetime(2025, 7, 1, 9, 0, 0)
            )

            db.add(policy_change)

            print(
                f"Policy change created: "
                f"{change_info['policy_number']} - "
                f"{change_info['change_type']}"
            )

    print("\nPolicy change seeding completed!")


def seed_claims():

    submission_dates = [
        date(2024, 2, 15),
        date(2024, 6, 15),
        date(2025, 3, 15),
        date(2025, 8, 15),
        date(2025, 11, 15),
        date(2026, 2, 15)
    ]

    # Map policy types to realistic claim categories.
    claim_type_mapping = {
        "health": "hospitalization",
        "motor": "vehicle_damage",
        "life": "life_benefit",
        "property": "property_damage",
        "travel": "travel_delay"
    }

    rejection_reason_codes = [
        "WAITING_PERIOD",
        "MISSING_DOCUMENT",
        "POLICY_EXPIRED",
        "EXCLUDED_TREATMENT",
        "PRE_EXISTING_CONDITION",
        "COVERAGE_LIMIT"
    ]

    with SessionLocal.begin() as db:

        # 1. Find organization
        organization = db.scalar(
            select(Organization).where(
                Organization.slug == "aarohan-insurance"
            )
        )

        if organization is None:
            raise ValueError("Organization not found.")

        # 2. Retrieve all policies
        policies = db.scalars(
            select(Policy)
            .where(
                Policy.organization_id == organization.id
            )
            .order_by(Policy.policy_number)
        ).all()

        if not policies:
            raise ValueError("No policies found. Seed policies first.")

        # 3. Retrieve rejection reasons
        rejection_reasons = db.scalars(
            select(RejectionReason).where(
                RejectionReason.organization_id == organization.id
            )
        ).all()

        reason_lookup = {
            reason.reason_code: reason
            for reason in rejection_reasons
        }

        for reason_code in rejection_reason_codes:
            if reason_code not in reason_lookup:
                raise ValueError(
                    f"Rejection reason not found: {reason_code}"
                )

        total_created = 0

        # 4. Generate six claims for every policy
        for policy_index, policy in enumerate(policies):

            customer = db.get(Customer, policy.customer_id)

            if customer is None:
                raise ValueError(
                    f"Customer not found for {policy.policy_number}"
                )

            region = db.get(Region, customer.region_id)

            if region is None:
                raise ValueError(
                    f"Region not found for {policy.policy_number}"
                )

            # Retrieve policy versions
            policy_versions = db.scalars(
                select(PolicyVersion)
                .where(
                    PolicyVersion.policy_id == policy.id
                )
                .order_by(PolicyVersion.version_number)
            ).all()

            if not policy_versions:
                raise ValueError(
                    f"No policy versions found for {policy.policy_number}"
                )

            for period_index, submission_date in enumerate(submission_dates):

                claim_number = (
                    f"AAR-CLM-"
                    f"{policy_index * len(submission_dates) + period_index + 1:06d}"
                )

                # 5. Check whether claim already exists
                existing_claim = db.scalar(
                    select(Claim).where(
                        Claim.organization_id == organization.id,
                        Claim.claim_number == claim_number
                    )
                )

                if existing_claim is not None:
                    print(f"Claim already exists: {claim_number}")
                    continue

                # 6. Select the policy version applicable
                # on the claim submission date.
                applicable_versions = [
                    version
                    for version in policy_versions
                    if (
                        version.effective_from <= submission_date
                        and (
                            version.effective_to is None
                            or submission_date <= version.effective_to
                        )
                    )
                ]

                if len(applicable_versions) != 1:
                    raise ValueError(
                        f"Expected exactly one applicable policy version "
                        f"for {policy.policy_number} on {submission_date}, "
                        f"found {len(applicable_versions)}"
                    )

                policy_version = applicable_versions[0]

                # 7. Generate synthetic claim status.
                # Earlier periods: approximately 20% rejected.
                # Later periods: approximately 53% rejected.
                if period_index < 3:
                    is_rejected = policy_index % 5 == 0
                else:
                    is_rejected = policy_index % 2 == 0

                # Keep a small number of claims pending.
                is_pending = (
                    not is_rejected
                    and (policy_index + period_index) % 13 == 0
                )

                if is_rejected:
                    status = "rejected"
                elif is_pending:
                    status = "pending"
                else:
                    status = "approved"

                # 8. Generate claim amount
                claim_amount = Decimal(
                    50000
                    + (
                        policy_index * 13700
                        + period_index * 8300
                    ) % 250000
                ).quantize(Decimal("0.01"))

                if status == "approved":
                    approved_amount = (
                        claim_amount * Decimal("0.85")
                    ).quantize(Decimal("0.01"))
                else:
                    approved_amount = None

                incident_date = submission_date - timedelta(
                    days=20 + policy_index % 10
                )

                decision_date = (
                    submission_date + timedelta(days=7)
                    if status in ("approved", "rejected")
                    else None
                )

                claim_type = claim_type_mapping.get(
                    policy.policy_type,
                    "general"
                )

                # 9. Create claim
                claim = Claim(
                    organization_id=organization.id,
                    customer_id=customer.id,
                    region_id=region.id,
                    policy_id=policy.id,
                    policy_version_id=policy_version.id,
                    claim_number=claim_number,
                    claim_type=claim_type,
                    claim_amount=claim_amount,
                    approved_amount=approved_amount,
                    incident_date=incident_date,
                    submission_date=submission_date,
                    status=status,
                    decision_date=decision_date
                )

                db.add(claim)
                db.flush()

                # 10. Create claim submission event
                submitted_timestamp = datetime.combine(
                    submission_date,
                    time(9, 0),
                    tzinfo=timezone.utc
                )

                db.add(
                    ClaimEvent(
                        claim_id=claim.id,
                        event_type="submitted",
                        description=(
                            f"Claim {claim_number} was submitted "
                            f"by the customer."
                        ),
                        actor_type="customer",
                        event_timestamp=submitted_timestamp
                    )
                )

                # 11. Create decision event
                if status in ("approved", "rejected"):

                    decision_timestamp = datetime.combine(
                        decision_date,
                        time(15, 0),
                        tzinfo=timezone.utc
                    )

                    db.add(
                        ClaimEvent(
                            claim_id=claim.id,
                            event_type=status,
                            description=(
                                f"Claim {claim_number} was {status} "
                                f"after review."
                            ),
                            actor_type="claims_officer",
                            event_timestamp=decision_timestamp
                        )
                    )

                # 12. Link a rejection reason to rejected claims
                if status == "rejected":

                    reason_index = (
                        policy_index + period_index
                    ) % len(rejection_reason_codes)

                    reason_code = rejection_reason_codes[reason_index]

                    rejection_reason = reason_lookup[reason_code]

                    db.add(
                        ClaimRejectionReason(
                            organization_id=organization.id,
                            claim_id=claim.id,
                            rejection_reason_id=rejection_reason.id
                        )
                    )

                    print(
                        f"Claim rejected: {claim_number} "
                        f"| Reason: {reason_code}"
                    )

                else:
                    print(
                        f"Claim created: {claim_number} "
                        f"| Status: {status} "
                        f"| Version: {policy_version.version_number}"
                    )

                total_created += 1

    print("\nClaim seeding completed!")
    print(f"Total new claims created: {total_created}")


if __name__ == "__main__":
    seed_organization_and_regions()

    seed_customers()

    seed_policies()

    seed_rejection_reasons()

    seed_policy_changes()

    seed_claims()