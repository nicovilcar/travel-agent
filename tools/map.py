import re
import math
from functools import lru_cache

import httpx

from models.response_models import DayItinerary, MapPin


PHOTON_SEARCH_URL = "https://photon.komoot.io/api/"
REQUEST_HEADERS = {"User-Agent": "TravelAgentPlanner/1.0 (local educational project; contact: example@example.com)"}


def _clean_place_name(value: str) -> str:
    cleaned = re.sub(r"^(Visita a|Recorrido por|Paseo por)\s+", "", value).strip()
    cleaned = re.sub(r"\s*\([^)]*\)", "", cleaned).strip()
    return cleaned


def _format_address(properties: dict[str, object], fallback: str) -> str:
    street = str(properties.get("street") or "").strip()
    housenumber = str(properties.get("housenumber") or "").strip()
    postcode = str(properties.get("postcode") or "").strip()
    city = str(properties.get("city") or properties.get("county") or "").strip()
    country = str(properties.get("country") or "").strip()

    street_line = " ".join(part for part in [street, housenumber] if part)
    city_line = " ".join(part for part in [postcode, city] if part)
    address = ", ".join(part for part in [street_line, city_line, country] if part)
    return address or fallback


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 6371 * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


@lru_cache(maxsize=128)
def _geocode(query: str, lat: float | None = None, lon: float | None = None) -> dict[str, object] | None:
    params: dict[str, object] = {"q": query, "limit": 1, "lang": "en"}
    if lat is not None and lon is not None:
        params.update({"lat": lat, "lon": lon})

    try:
        response = httpx.get(
            PHOTON_SEARCH_URL,
            headers=REQUEST_HEADERS,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        features = response.json().get("features", [])
        if not features:
            return None
        feature = next((item for item in features if item.get("properties", {}).get("street")), features[0])
        lon, lat = feature["geometry"]["coordinates"]
        properties = feature.get("properties", {})
        return {"lat": lat, "lon": lon, "display_name": _format_address(properties, query)}
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        return None


def _extract_places(itinerary: list[DayItinerary]) -> list[str]:
    places: list[str] = []
    for day in itinerary:
        for block in (day.manana, day.tarde, day.noche):
            for item in block:
                if item.startswith(("Visita a ", "Recorrido por ", "Paseo por ")):
                    places.append(_clean_place_name(item))
    return list(dict.fromkeys(place for place in places if len(place) > 2))


def build_map_pins(destino: str, itinerary: list[DayItinerary], limit: int = 18) -> list[MapPin]:
    """Crea pins reales para el mapa usando Photon sobre datos OpenStreetMap."""
    pins: list[MapPin] = []
    candidate_places = _extract_places(itinerary)
    destination_result = _geocode(destino)
    destination_lat = float(destination_result["lat"]) if destination_result else None
    destination_lon = float(destination_result["lon"]) if destination_result else None

    seen_names = {destino.lower()} if pins else set()

    for index, place in enumerate(candidate_places[:limit], start=1):
        if place.lower() in seen_names:
            continue

        query = place if destino.lower() in place.lower() else f"{place}, {destino}"
        result = _geocode(query, destination_lat, destination_lon)
        is_precise = result is not None

        if result:
            result_lat = float(result["lat"])
            result_lon = float(result["lon"])
            if destination_lat is not None and destination_lon is not None:
                if _distance_km(destination_lat, destination_lon, result_lat, result_lon) > 80:
                    result = None
                    is_precise = False

        if not result:
            if destination_lat is None or destination_lon is None:
                continue
            # Si el lugar es demasiado generico para el geocodificador, lo mantenemos como referencia
            # aproximada cerca del centro del destino para que no desaparezca del mapa.
            offset = index * 0.0018
            result_lat = destination_lat + offset
            result_lon = destination_lon + offset
            result = {
                "display_name": f"Referencia aproximada en {destino}. Verifica la direccion exacta antes de reservar.",
            }

        pins.append(
            MapPin(
                nombre=place,
                latitud=result_lat,
                longitud=result_lon,
                descripcion=result.get("display_name", place),
                fuente="Photon / OpenStreetMap" if is_precise else "Referencia aproximada",
            )
        )
        seen_names.add(place.lower())

    if pins:
        return pins

    if destination_result:
        return [
            MapPin(
                nombre=destino,
                latitud=float(destination_result["lat"]),
                longitud=float(destination_result["lon"]),
                descripcion=destination_result.get("display_name", destino),
                fuente="Photon / OpenStreetMap",
            )
        ]

    return []
