from models.request_models import TripPlanRequest
from models.response_models import BudgetEstimate, TransportOption
from tools.budget import estimate_trip_budget


class BudgetAgent:
    """Subagente responsable del presupuesto."""

    def run(self, request: TripPlanRequest, days: int, transport_options: list[TransportOption]) -> BudgetEstimate:
        cheapest = min(transport_options, key=lambda option: option.coste_estimado)
        return estimate_trip_budget(request.presupuesto, request.numero_personas, days, cheapest.coste_estimado)
