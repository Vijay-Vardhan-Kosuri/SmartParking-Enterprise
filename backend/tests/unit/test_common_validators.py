from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.common.validators import (
    validate_coordinates,
    validate_license_plate,
    validate_phone_number,
    validate_positive_rate,
)


@pytest.mark.unit
def test_license_plate_validator_normalizes_and_rejects_invalid():
    assert validate_license_plate(" ka01ab1234 ") == "KA01AB1234"
    with pytest.raises(ValidationError):
        validate_license_plate("A")
    with pytest.raises(ValidationError):
        validate_license_plate("BAD PLATE!")


@pytest.mark.unit
def test_phone_and_rate_and_coordinate_validators():
    assert validate_phone_number("+91 9876543210") == "+919876543210"
    with pytest.raises(ValidationError):
        validate_phone_number("abc123")

    assert validate_positive_rate(Decimal("5.50")) == Decimal("5.50")
    with pytest.raises(ValidationError):
        validate_positive_rate(Decimal("0.00"))

    validate_coordinates(Decimal("12.9716"), Decimal("77.5946"))
    with pytest.raises(ValidationError):
        validate_coordinates(Decimal("95.0"), Decimal("77.0"))
