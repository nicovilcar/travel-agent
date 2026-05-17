from typing import Dict, List

from pydantic import BaseModel, Field


class DayItinerary(BaseModel):
    dia: int
    titulo: str
    manana: List[str]
    tarde: List[str]
    noche: List[str]


class BudgetEstimate(BaseModel):
    moneda: str = "EUR"
    total_estimado: float
    por_persona: float
    desglose: Dict[str, float]
    dentro_presupuesto: bool
    margen: float


class WeatherEstimate(BaseModel):
    destino: str
    fechas: str
    temperatura_media_c: int
    condicion: str
    recomendacion: str
    fuente: str = "simulada"


class TransportOption(BaseModel):
    tipo: str
    origen: str
    destino: str
    duracion_estimada: str
    coste_estimado: float
    notas: str
    fuente: str = "simulada"


class DestinationImage(BaseModel):
    url: str
    fuente: str
    descripcion: str


class MapPin(BaseModel):
    nombre: str
    latitud: float
    longitud: float
    descripcion: str
    fuente: str = "Photon / OpenStreetMap"


class TripPlanResponse(BaseModel):
    resumen_viaje: str
    presupuesto_estimado: BudgetEstimate
    itinerario_dia_por_dia: List[DayItinerary]
    recomendaciones: List[str]
    checklist: List[str]
    clima_estimado: WeatherEstimate
    transporte: List[TransportOption] = Field(default_factory=list)
    fuentes: List[str] = Field(default_factory=list)
    imagen_destino: DestinationImage | None = None
    mapa_pins: List[MapPin] = Field(default_factory=list)
