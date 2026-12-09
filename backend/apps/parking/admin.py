from django.contrib import admin

from apps.parking.models import MaintenanceRecord, ParkingRate, ParkingSlot, ParkingZone

admin.site.register(ParkingZone)
admin.site.register(ParkingSlot)
admin.site.register(ParkingRate)
admin.site.register(MaintenanceRecord)
