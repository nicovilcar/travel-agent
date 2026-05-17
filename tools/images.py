import httpx


REQUEST_HEADERS = {"User-Agent": "TravelAgentPlanner/1.0 (local educational project; contact: example@example.com)"}
WIKIVOYAGE_API_URL = "https://es.wikivoyage.org/w/api.php"
WIKIPEDIA_API_URL = "https://es.wikipedia.org/w/api.php"


def _fetch_page_image(api_url: str, destino: str, source_name: str) -> dict[str, str] | None:
    try:
        response = httpx.get(
            api_url,
            headers=REQUEST_HEADERS,
            params={
                "action": "query",
                "titles": destino,
                "prop": "pageimages",
                "piprop": "original|thumbnail",
                "pithumbsize": 1600,
                "format": "json",
            },
            timeout=8,
        )
        response.raise_for_status()
        pages = response.json().get("query", {}).get("pages", {})
        for page in pages.values():
            image = page.get("original") or page.get("thumbnail")
            image_url = image.get("source") if image else None
            if image_url:
                return {
                    "url": image_url,
                    "fuente": source_name,
                    "descripcion": f"Imagen de fondo de {page.get('title', destino)}",
                }
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        return None
    return None


def get_destination_image(destino: str) -> dict[str, str] | None:
    """Obtiene una imagen real del destino desde fuentes Wikimedia sin API key."""
    return _fetch_page_image(WIKIVOYAGE_API_URL, destino, "Wikiviajes / Wikimedia Commons") or _fetch_page_image(
        WIKIPEDIA_API_URL,
        destino,
        "Wikipedia / Wikimedia Commons",
    )
