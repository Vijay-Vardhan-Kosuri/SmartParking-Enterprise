import re
from decimal import Decimal

from django.core.exceptions import ValidationError

PLATE_PATTERN = re.compile(r"^[A-Z0-9-]{4,15}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")


def validate_license_plate(value: str) -> str:
    cleaned = value.strip().upper()
    if not PLATE_PATTERN.match(cleaned):
        raise ValidationError("License plate must be 4-15 alphanumeric characters or hyphens.")
    return cleaned


def validate_phone_number(value: str) -> str:
    cleaned = value.strip().replace(" ", "")
    if cleaned and not PHONE_PATTERN.match(cleaned):
        raise ValidationError("Phone number must contain 7-15 digits with optional leading +.")
    return cleaned


def validate_positive_rate(value: Decimal) -> Decimal:
    if value <= Decimal("0.00"):
        raise ValidationError("Rate must be greater than zero.")
    return value


def validate_coordinates(latitude: Decimal | None, longitude: Decimal | None) -> None:
    if latitude is not None and (latitude < Decimal("-90") or latitude > Decimal("90")):
        raise ValidationError("Latitude must be between -90 and 90.")
    if longitude is not None and (longitude < Decimal("-180") or longitude > Decimal("180")):
        raise ValidationError("Longitude must be between -180 and 180.")
