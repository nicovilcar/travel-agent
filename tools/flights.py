import math

from models.response_models import TransportOption
from tools.geocoding import geocode_city


def _distance_km(origin: dict[str, object], destination: dict[str, object]) -> float:
    lat1 = math.radians(float(origin["latitude"]))
    lon1 = math.radians(float(origin["longitude"]))
    lat2 = math.radians(float(destination["latitude"]))
    lon2 = math.radians(float(destination["longitude"]))

    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371 * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _format_duration(hours: float) -> str:
    total_minutes = int(round(hours * 60))
    whole_hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{whole_hours}h {minutes:02d}m"


def search_transport_options(ciudad_origen: str, destino: str, numero_personas: int) -> list[TransportOption]:
    origin = geocode_city(ciudad_origen)
    destination = geocode_city(destino)

    if origin and destination:
        distance = _distance_km(origin, destination)
        flight_cost = (55 + distance * 0.09) * numero_personas
        train_cost = (30 + distance * 0.12) * numero_personas
        options = [
            TransportOption(
                tipo="vuelo",
                origen=ciudad_origen,
                destino=destino,
                duracion_estimada=_format_duration(2.2 + distance / 760),
                coste_estimado=round(flight_cost, 2),
                notas=f"Estimacion basada en distancia real aproximada: {round(distance)} km.",
                fuente="Open-Meteo Geocoding + estimacion por distancia",
            ),
            TransportOption(
                tipo="tren / transporte terrestre",
                origen=ciudad_origen,
                destino=destino,
                duracion_estimada=_format_duration(max(2.0, distance / 170)),
                coste_estimado=round(train_cost, 2),
                notas="Estimacion orientativa; para disponibilidad real haria falta integrar proveedor ferroviario o GDS.",
                fuente="Open-Meteo Geocoding + estimacion por distancia",
            ),
        ]
        return sorted(options, key=lambda option: option.coste_estimado)

    return [
        TransportOption(
            tipo="vuelo",
            origen=ciudad_origen,
            destino=destino,
            duracion_estimada="2h 30m",
            coste_estimado=round(145.0 * numero_personas, 2),
            notas="Tarifa simulada con equipaje de mano incluido.",
            fuente="fallback local",
        ),
        TransportOption(
            tipo="tren / transporte terrestre",
            origen=ciudad_origen,
            destino=destino,
            duracion_estimada="8h 15m",
            coste_estimado=round(95.0 * numero_personas, 2),
            notas="Opcion mas lenta, util si se prioriza flexibilidad.",
            fuente="fallback local",
        ),
    ]
