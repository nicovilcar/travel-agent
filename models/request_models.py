from typing import List

from pydantic import BaseModel, Field, field_validator


class TripPlanRequest(BaseModel):
    destino: str = Field(..., min_length=1)
    ciudad_origen: str = Field(..., min_length=1)
    fechas: str = Field(..., min_length=1)
    presupuesto: float = Field(..., gt=0)
    intereses: List[str] = Field(default_factory=list)
    numero_personas: int = Field(..., gt=0)

    @field_validator("destino", "ciudad_origen", "fechas")
    @classmethod
    def clean_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacio.")
        return cleaned

    @field_validator("intereses")
    @classmethod
    def normalize_interests(cls, values: List[str]) -> List[str]:
        return [value.strip().lower() for value in values if value.strip()]
