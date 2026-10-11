import os

os.environ.setdefault("JWT_SECRET", "test-secret-value-that-is-more-than-32-characters")

from app.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_round_trip():
    password = "StrongPassword123!"
    encoded = hash_password(password)
    assert encoded != password
    assert verify_password(password, encoded)
    assert not verify_password("WrongPassword123!", encoded)


def test_access_token_round_trip():
    token = create_access_token("12345678-1234-5678-1234-567812345678")
    assert decode_access_token(token) == "12345678-1234-5678-1234-567812345678"
