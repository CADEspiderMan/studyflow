from app.security import hash_password , verify_password , create_access_token , decode_access_token



def test_hash_pasword():
    plain = "password123"
    hashed = hash_password(plain)

    assert hashed != plain

def test_verify_password_success():
    plain = "MyPassword123"
    hashed = hash_password(plain)

    assert verify_password(plain , hashed) is True

def test_verify_password_wrong_password():
    hashed = hash_password("MyPassword123")

    assert verify_password("wrongPassword" , hashed) is False

def test_verify_password_two():
    plain = "password123"

    hashed1 = hash_password(plain)
    hashed2 = hash_password(plain)

    assert verify_password(plain , hashed1) is True
    assert verify_password(plain , hashed2) is True
    assert hashed1 != hashed2


