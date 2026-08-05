"""Security primitives tests."""
from __future__ import annotations

from videoforge.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("mysecret123")
    assert hashed != "mysecret123"
    assert verify_password("mysecret123", hashed)
    assert not verify_password("wrongpass", hashed)


def test_password_hashes_are_salted() -> None:
    h1 = hash_password("same-password")
    h2 = hash_password("same-password")
    assert h1 != h2


def test_access_token_roundtrip() -> None:
    token = create_access_token(42, {"username": "tester"})
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "42"
    assert payload["username"] == "tester"


def test_access_token_invalid() -> None:
    assert decode_access_token("not-a-valid-token") is None
