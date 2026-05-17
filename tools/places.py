import math
from functools import lru_cache

import httpx

from tools.geocoding import geocode_city


PHOTON_SEARCH_URL = "https://photon.komoot.io/api/"
REQUEST_HEADERS = {"User-Agent": "TravelAgentPlanner/1.0 (local educational project; contact: example@example.com)"}

INTEREST_QUERIES = {
    "historia": ["monument", "museum", "historic site"],
    "comida": ["market", "trattoria", "restaurant"],
    "arte": ["art gallery", "museum", "theatre"],
    "naturaleza": ["park", "garden", "viewpoint"],
    "arquitectura": ["architecture", "palace", "church"],
    "museos": ["museum", "gallery", "exhibition"],
    "vida nocturna": ["bar", "pub", "club"],
    "compras": ["shopping street", "market", "mall"],
    "familia": ["zoo", "aquarium", "playground"],
    "romantico": ["viewpoint", "garden", "restaurant"],
    "aventura": ["climbing", "bike rental", "sports centre"],
    "relax": ["spa", "thermal baths", "garden"],
    "lujo": ["boutique", "fine dining", "hotel"],
    "local": ["market", "cafe", "neighbourhood"],
    "fotografia": ["viewpoint", "monument", "bridge"],
    "religion": ["church", "cathedral", "place of worship"],
    "playa": ["beach", "promenade", "marina"],
    "musica": ["concert hall", "music venue", "theatre"],
    "deporte": ["stadium", "sports centre", "bike rental"],
    "cafe": ["cafe", "bakery", "coffee"],
    "gastronomia premium": ["fine dining", "wine bar", "restaurant"],
    "gratis": ["park", "viewpoint", "monument"],
}

FALLBACK_QUERIES = ["monument", "museum", "market", "park"]


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 6371 * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _has_street(properties: dict[str, object]) -> bool:
    return bool(properties.get("street"))


@lru_cache(maxsize=128)
def _search_photon(query: str, lat: float, lon: float) -> list[dict[str, object]]:
    try:
        response = httpx.get(
            PHOTON_SEARCH_URL,
            headers=REQUEST_HEADERS,
            params={"q": query, "limit": 8, "lang": "en", "lat": lat, "lon": lon},
            timeout=10,
        )
        response.raise_for_status()
        return response.json().get("features", [])
    except (httpx.HTTPError, ValueError, TypeError):
        return []


def _poi_candidates(destino: str, intereses: list[str]) -> list[str]:
    queries: list[str] = []
    for interest in intereses:
        queries.extend(INTEREST_QUERIES.get(interest.lower(), [interest]))
    if not queries:
        queries = FALLBACK_QUERIES
    return [f"{query} {destino}" for query in dict.fromkeys(queries)]


def get_places_for_interests(destino: str, intereses: list[str]) -> list[str]:
    """Devuelve POIs concretos con direccion geocodificable para poder pintar calles exactas."""
    location = geocode_city(destino)
    if location:
        destination_lat = float(location["latitude"])
        destination_lon = float(location["longitude"])
        places: list[str] = []

        for query in _poi_candidates(destino, intereses):
            added_for_query = 0
            for feature in _search_photon(query, destination_lat, destination_lon):
                properties = feature.get("properties", {})
                coordinates = feature.get("geometry", {}).get("coordinates", [])
                if len(coordinates) != 2 or not properties.get("name") or not _has_street(properties):
                    continue

                lon, lat = float(coordinates[0]), float(coordinates[1])
                if _distance_km(destination_lat, destination_lon, lat, lon) > 35:
                    continue

                places.append(str(properties["name"]))
                added_for_query += 1
                if added_for_query >= 2:
                    break

        unique_places = list(dict.fromkeys(places))
        if unique_places:
            return unique_places[:10]

    return [
        f"Centro historico de {destino}",
        f"Museo principal de {destino}",
        f"Mercado central de {destino}",
        f"Parque urbano de {destino}",
    ]
