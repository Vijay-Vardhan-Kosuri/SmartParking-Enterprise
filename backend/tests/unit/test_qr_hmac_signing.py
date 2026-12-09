import pytest

from apps.reservations.services import generate_signed_qr_token


@pytest.mark.unit
def test_signed_qr_token_contains_reference_and_signature():
    token = generate_signed_qr_token("SP-12345678")
    parts = token.split(":")
    assert len(parts) == 3
    assert parts[0] == "SP-12345678"
    assert len(parts[2]) == 16
