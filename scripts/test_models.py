
from app.database.base import Base

from sqlalchemy.orm import configure_mappers

from app.database.models import (
    Organization,
    Region,
    Customer,
    Policy,
    PolicyVersion,
    Claim,
    ClaimEvent,
    RejectionReason,
    ClaimRejectionReason,
    PolicyChange
)


def test_models():

    configure_mappers()

    print("All SQLAlchemy relationships configured successfully!\n")

    print("Registered database tables:\n")

    for table_name in Base.metadata.tables:
        print("-", table_name)

    print("\nPolicyChange columns:")

    for column in PolicyChange.__table__.columns:
        print("-", column.name, column.type)

    print("\nAll ten models registered successfully!")


if __name__ == "__main__":
    test_models()
