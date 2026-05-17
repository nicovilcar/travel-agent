import re

from agents.budget_agent import BudgetAgent
from agents.itinerary_agent import ItineraryAgent
from agents.transport_agent import TransportAgent
from models.request_models import TripPlanRequest
from models.response_models import DestinationImage, TripPlanResponse
from tools.images import get_destination_image
from tools.map import build_map_pins
from tools.weather import get_weather_estimate


class TravelPlannerAgent:
    """Agente principal que coordina BudgetAgent, ItineraryAgent y TransportAgent."""

    def __init__(self) -> None:
        self.budget_agent = BudgetAgent()
        self.itinerary_agent = ItineraryAgent()
        self.transport_agent = TransportAgent()

    def run(self, request: TripPlanRequest) -> TripPlanResponse:
        days = self._infer_days(request.fechas)
        transport = self.transport_agent.run(request)
        budget = self.budget_agent.run(request, days, transport)
        itinerary = self.itinerary_agent.run(request, days)
        weather = get_weather_estimate(request.destino, request.fechas)
        image_data = get_destination_image(request.destino)
        destination_image = DestinationImage(**image_data) if image_data else None
        map_pins = build_map_pins(request.destino, itinerary)
        sources = self._build_sources(weather.fuente, transport, destination_image, bool(map_pins))

        recommendations = [
            f"Reserva alojamiento centrico en {request.destino}.",
            "Compra entradas con antelacion para visitas demandadas.",
            "Deja una franja libre cada tarde para descansar o improvisar.",
        ]
        if not budget.dentro_presupuesto:
            recommendations.append("El plan supera el presupuesto: reduce alojamiento o actividades de pago.")

        return TripPlanResponse(
            resumen_viaje=(
                f"Viaje de {days} dias a {request.destino} desde {request.ciudad_origen} "
                f"para {request.numero_personas} persona(s)."
            ),
            presupuesto_estimado=budget,
            itinerario_dia_por_dia=itinerary,
            recomendaciones=recommendations,
            checklist=[
                "Documento de identidad o pasaporte vigente",
                "Seguro de viaje",
                "Reservas de transporte y alojamiento",
                "Calzado comodo",
                "Cargador y bateria externa",
            ],
            clima_estimado=weather,
            transporte=transport,
            fuentes=sources,
            imagen_destino=destination_image,
            mapa_pins=map_pins,
        )

    def _infer_days(self, fechas: str) -> int:
        match = re.search(r"(\d{1,2})\s*[-/]\s*(\d{1,2})", fechas)
        if not match:
            return 3
        return max(1, min(int(match.group(2)) - int(match.group(1)) + 1, 14))

    def _build_sources(
        self,
        weather_source: str,
        transport: list[object],
        destination_image: DestinationImage | None,
        has_map_pins: bool,
    ) -> list[str]:
        sources = [
            f"Clima: {weather_source}",
            "Lugares: Photon / OpenStreetMap con fallback local",
        ]
        transport_sources = sorted({getattr(option, "fuente", "simulada") for option in transport})
        sources.append(f"Transporte: {', '.join(transport_sources)}")
        if destination_image:
            sources.append(f"Imagen: {destination_image.fuente}")
        if has_map_pins:
            sources.append("Mapa: OpenStreetMap + Photon")
        return sources
