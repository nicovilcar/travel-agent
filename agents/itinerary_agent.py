from models.request_models import TripPlanRequest
from models.response_models import DayItinerary
from tools.places import get_places_for_interests


class ItineraryAgent:
    """Subagente que crea el itinerario dia por dia."""

    def run(self, request: TripPlanRequest, days: int) -> list[DayItinerary]:
        places = get_places_for_interests(request.destino, request.intereses)
        itinerary: list[DayItinerary] = []
        for index in range(days):
            itinerary.append(
                DayItinerary(
                    dia=index + 1,
                    titulo=f"Dia {index + 1} en {request.destino}",
                    manana=["Desayuno cerca del alojamiento", f"Visita a {places[index % len(places)]}"],
                    tarde=["Almuerzo en zona local", f"Recorrido por {places[(index + 1) % len(places)]}"],
                    noche=[
                        f"Cena adaptada a intereses: {', '.join(request.intereses) or 'cultura local'}",
                        f"Paseo por {places[(index + 2) % len(places)]}",
                    ],
                )
            )
        return itinerary
