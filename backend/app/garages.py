"""Finds repair shops near a location using OpenStreetMap data via the Overpass API.
Open source and free, no API key. Public servers can be slow or rate-limited."""
import json
import math
import urllib.parse
import urllib.request

OVERPASS = "https://overpass-api.de/api/interpreter"


def _km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def find_garages(lat: float, lon: float, radius_km: float = 10):
    radius_m = int(radius_km * 1000)
    query = f"""[out:json][timeout:25];
(
  node["shop"="car_repair"](around:{radius_m},{lat},{lon});
  node["amenity"="car_repair"](around:{radius_m},{lat},{lon});
  way["shop"="car_repair"](around:{radius_m},{lat},{lon});
);
out center 30;"""
    data = urllib.parse.urlencode({"data": query}).encode()
    req = urllib.request.Request(OVERPASS, data=data, headers={"User-Agent": "EngineHealthMonitor/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode())

    garages = []
    for el in payload.get("elements", []):
        glat = el.get("lat") or (el.get("center") or {}).get("lat")
        glon = el.get("lon") or (el.get("center") or {}).get("lon")
        if glat is None or glon is None:
            continue
        tags = el.get("tags", {})
        garages.append({
            "name": tags.get("name", "Unnamed repair shop"),
            "lat": glat, "lon": glon,
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "distance_km": round(_km(lat, lon, glat, glon), 2),
        })
    garages.sort(key=lambda g: g["distance_km"])
    return garages
