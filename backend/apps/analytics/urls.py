from django.urls import path

from apps.analytics.views import (
    ExportAnalyticsCSVView,
    ExportAnalyticsPDFView,
    OverviewAnalyticsView,
)

urlpatterns = [
    path("overview/", OverviewAnalyticsView.as_view(), name="analytics-overview"),
    path("export/csv/", ExportAnalyticsCSVView.as_view(), name="analytics-export-csv"),
    path("export/pdf/", ExportAnalyticsPDFView.as_view(), name="analytics-export-pdf"),
]
