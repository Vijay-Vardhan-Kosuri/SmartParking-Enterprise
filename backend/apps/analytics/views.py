import csv
import io
from datetime import timedelta

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.facilities.models import ParkingFacility
from apps.parking.models import ParkingSlot
from apps.payments.models import Payment
from apps.rbac.permissions import HasPermission
from apps.reservations.models import Reservation


class OverviewAnalyticsView(APIView):
    """System-wide and facility-level KPIs for dashboards."""

    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = [
        "analytics.view_system",
        "analytics.view_facility",
        "analytics.view_financial",
    ]

    def get(self, request):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        total_facilities = ParkingFacility.objects.filter(is_active=True).count()
        total_slots = ParkingSlot.objects.filter(is_active=True).count()
        available_slots = ParkingSlot.objects.filter(is_active=True, status="AVAILABLE").count()
        occupied_slots = ParkingSlot.objects.filter(is_active=True, status="OCCUPIED").count()

        active_reservations = Reservation.objects.filter(status__in=("CONFIRMED", "ACTIVE")).count()
        completed_reservations = Reservation.objects.filter(status="COMPLETED").count()
        cancelled_reservations = Reservation.objects.filter(status="CANCELLED").count()

        daily_revenue = (
            Payment.objects.filter(status="SUCCEEDED", paid_at__gte=today_start).aggregate(total=Sum("amount"))["total"]
            or 0
        )
        monthly_revenue = (
            Payment.objects.filter(status="SUCCEEDED", paid_at__gte=month_start).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        utilization = round((occupied_slots / total_slots * 100), 2) if total_slots else 0.0

        daily_trend_qs = (
            Payment.objects.filter(status="SUCCEEDED", created_at__gte=now - timedelta(days=14))
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(revenue=Sum("amount"), transactions=Count("id"))
            .order_by("day")
        )
        daily_trend = [
            {
                "date": str(item["day"]),
                "revenue": float(item["revenue"] or 0),
                "transactions": item["transactions"],
            }
            for item in daily_trend_qs
        ]

        facility_performance = list(
            ParkingFacility.objects.filter(is_active=True)
            .annotate(
                slot_count=Count("slots", distinct=True),
                reservation_count=Count("reservations", distinct=True),
            )
            .values("id", "name", "code", "city", "slot_count", "reservation_count")[:10]
        )

        return Response(
            {
                "total_facilities": total_facilities,
                "total_slots": total_slots,
                "available_slots": available_slots,
                "occupied_slots": occupied_slots,
                "utilization_percent": utilization,
                "active_reservations": active_reservations,
                "completed_reservations": completed_reservations,
                "cancelled_reservations": cancelled_reservations,
                "daily_revenue": float(daily_revenue),
                "monthly_revenue": float(monthly_revenue),
                "daily_trend": daily_trend,
                "facility_performance": facility_performance,
            }
        )


class ExportAnalyticsCSVView(APIView):
    """Export reservation & payment summary as CSV."""

    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "analytics.export"

    def get(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="smartparking-report.csv"'
        writer = csv.writer(response)
        writer.writerow(["Booking Reference", "Facility", "Slot", "Status", "Total Amount", "Created At"])
        for res in Reservation.objects.select_related("facility", "slot").all()[:500]:
            writer.writerow(
                [
                    res.booking_reference,
                    res.facility.name,
                    res.slot.slot_code,
                    res.status,
                    str(res.total_amount),
                    res.created_at.isoformat(),
                ]
            )
        return response


class ExportAnalyticsPDFView(APIView):
    """Export system analytics summary as PDF."""

    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "analytics.export"

    def get(self, request):
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, 750, "SmartParking Analytics Executive Report")
        pdf.setFont("Helvetica", 11)
        pdf.drawString(50, 720, f"Generated At: {timezone.now().isoformat()}")
        pdf.drawString(50, 700, f"Total Facilities: {ParkingFacility.objects.count()}")
        pdf.drawString(50, 680, f"Total Slots: {ParkingSlot.objects.count()}")
        pdf.drawString(50, 660, f"Total Reservations: {Reservation.objects.count()}")
        total_rev = Payment.objects.filter(status="SUCCEEDED").aggregate(total=Sum("amount"))["total"] or 0
        pdf.drawString(50, 640, f"Total Revenue: ${total_rev}")
        pdf.showPage()
        pdf.save()
        response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="smartparking-analytics.pdf"'
        return response
