from django.urls import re_path

from apps.parking.consumers import ParkingOccupancyConsumer

websocket_urlpatterns = [
    re_path(r"ws/parking/(?P<facility_id>[^/]+)/$", ParkingOccupancyConsumer.as_asgi()),
]
