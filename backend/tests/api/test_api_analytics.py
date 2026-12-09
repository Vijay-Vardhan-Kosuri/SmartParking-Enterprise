import pytest
from django.urls import reverse


@pytest.mark.api
def test_analytics_overview_and_csv_pdf_exports(auth_client, sample_facility):
    client, _ = auth_client("fin_an@smartparking.city", role="FINANCE_MANAGER")
    ov = client.get(reverse("analytics-overview"))
    assert ov.status_code == 200
    assert ov.data["total_facilities"] >= 1
    csv_resp = client.get(reverse("analytics-export-csv"))
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp["Content-Type"]
    pdf_resp = client.get(reverse("analytics-export-pdf"))
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF")
