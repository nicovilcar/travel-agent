import httpx

from models.response_models import WeatherEstimate
from tools.geocoding import geocode_city


OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _describe_weather(precipitation: float) -> str:
    if precipitation >= 12:
        return "Probabilidad alta de lluvia"
    if precipitation >= 3:
        return "Variable con posibles lluvias"
    return "Mayormente estable"


def get_weather_estimate(destino: str, fechas: str) -> WeatherEstimate:
    location = geocode_city(destino)
    if location:
        try:
            response = httpx.get(
                OPEN_METEO_FORECAST_URL,
                params={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"],
                    "daily": "temperature_2m_mean,precipitation_sum",
                    "forecast_days": 7,
                    "timezone": location.get("timezone", "auto"),
                },
                timeout=8,
            )
            response.raise_for_status()
            daily = response.json()["daily"]
            temperatures = [value for value in daily["temperature_2m_mean"] if value is not None]
            precipitation = sum(value or 0 for value in daily["precipitation_sum"])
            mean_temperature = round(sum(temperatures) / len(temperatures))
            condition = _describe_weather(precipitation)

            return WeatherEstimate(
                destino=destino,
                fechas=fechas,
                temperatura_media_c=mean_temperature,
                condicion=condition,
                recomendacion=(
                    "Datos reales de Open-Meteo para la ventana de forecast disponible. "
                    "Si tus fechas quedan fuera de los proximos 16 dias, usalo como referencia climatica cercana."
                ),
                fuente="Open-Meteo Forecast API",
            )
        except (httpx.HTTPError, KeyError, ZeroDivisionError, TypeError):
            pass

    warm_destinations = {"roma", "madrid", "barcelona", "lisboa", "atenas", "sevilla"}
    if destino.strip().lower() in warm_destinations:
        return WeatherEstimate(
            destino=destino,
            fechas=fechas,
            temperatura_media_c=29,
            condicion="Soleado con tardes calidas",
            recomendacion="Lleva ropa ligera, botella reutilizable y reserva exteriores por la manana.",
            fuente="fallback local",
        )
    return WeatherEstimate(
        destino=destino,
        fechas=fechas,
        temperatura_media_c=22,
        condicion="Variable con posibilidad de nubes",
        recomendacion="Incluye una chaqueta ligera y deja margen para planes bajo techo.",
        fuente="fallback local",
    )
