import pytest

from apps.payments.models import Payment


@pytest.mark.security
def test_payment_model_has_no_raw_card_or_cvv_fields():
    field_names = {f.name for f in Payment._meta.get_fields()}
    assert "card_number" not in field_names
    assert "cvv" not in field_names
    assert "pan" not in field_names
    assert "card_last4" in field_names
