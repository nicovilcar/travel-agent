from agents.planner import TravelPlannerAgent
from models.request_models import TripPlanRequest
from models.response_models import TripPlanResponse


class TripService:
    """Capa de aplicacion usada por FastAPI."""

    def __init__(self) -> None:
        self.planner = TravelPlannerAgent()

    def plan_trip(self, request: TripPlanRequest) -> TripPlanResponse:
        return self.planner.run(request)
