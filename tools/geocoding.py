import httpx


OPEN_METEO_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def geocode_city(city: str) -> dict[str, object] | None:
    """Busca coordenadas reales con Open-Meteo Geocoding."""
    try:
        response = httpx.get(
            OPEN_METEO_GEOCODING_URL,
            params={"name": city, "count": 1, "language": "es", "format": "json"},
            timeout=8,
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        if not results:
            return None
        return results[0]
    except httpx.HTTPError:
        return None
