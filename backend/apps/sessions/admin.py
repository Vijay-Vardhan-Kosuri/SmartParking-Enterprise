from django.contrib import admin

from apps.sessions.models import ParkingSession, QRVerification

admin.site.register(ParkingSession)
admin.site.register(QRVerification)
