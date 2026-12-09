import math
from collections.abc import Iterable

from apps.facilities.models import ParkingFacility


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two coordinates."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def find_nearby_facilities(
    facilities: Iterable[ParkingFacility],
    user_lat: float,
    user_lon: float,
    max_km: float = 25.0,
) -> list[tuple[ParkingFacility, float]]:
    """Return active facilities within max_km sorted by distance."""
    results: list[tuple[ParkingFacility, float]] = []
    for fac in facilities:
        if fac.latitude is None or fac.longitude is None or not fac.is_active:
            continue
        dist = haversine_km(user_lat, user_lon, float(fac.latitude), float(fac.longitude))
        if dist <= max_km:
            results.append((fac, dist))
    results.sort(key=lambda item: item[1])
    return results
