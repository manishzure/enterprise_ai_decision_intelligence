
from app.core.security import hash_password, verify_password


def test_password_security():

    password = "TestPassword@123"

    # Generate password hash
    hashed_password = hash_password(password)

    print("\nPassword hashing test")
    print("---------------------")

    print("Password hashed successfully:", bool(hashed_password))

    # Verify correct password
    correct_password = verify_password(
        password,
        hashed_password
    )

    print("Correct password verification:", correct_password)

    # Verify incorrect password
    wrong_password = verify_password(
        "WrongPassword@123",
        hashed_password
    )

    print("Wrong password verification:", wrong_password)

    # Assertions
    assert hashed_password != password
    assert correct_password is True
    assert wrong_password is False

    print("\nAll password security tests passed!")


if __name__ == "__main__":
    test_password_security()
