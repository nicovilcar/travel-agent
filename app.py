from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from models.request_models import TripPlanRequest
from models.response_models import TripPlanResponse
from services.trip_service import TripService

app = FastAPI(title="Travel Agent API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
trip_service = TripService()
BASE_DIR = Path(__file__).resolve().parent


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/plan-trip", response_model=TripPlanResponse)
def plan_trip(request: TripPlanRequest) -> TripPlanResponse:
    try:
        return trip_service.plan_trip(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="No se pudo generar el plan de viaje.") from exc
