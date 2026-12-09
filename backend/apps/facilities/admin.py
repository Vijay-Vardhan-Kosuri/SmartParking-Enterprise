from django.contrib import admin

from apps.facilities.models import FacilityStaff, OperatingHours, ParkingFacility

admin.site.register(ParkingFacility)
admin.site.register(OperatingHours)
admin.site.register(FacilityStaff)
