from models.request_models import TripPlanRequest
from models.response_models import TransportOption
from tools.flights import search_transport_options


class TransportAgent:
    """Subagente que propone transporte simulado."""

    def run(self, request: TripPlanRequest) -> list[TransportOption]:
        return search_transport_options(request.ciudad_origen, request.destino, request.numero_personas)
