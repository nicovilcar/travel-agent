from models.response_models import BudgetEstimate


def estimate_trip_budget(presupuesto: float, numero_personas: int, dias: int, transport_total: float) -> BudgetEstimate:
    alojamiento = 95.0 * dias * numero_personas
    comida = 38.0 * dias * numero_personas
    actividades = 28.0 * dias * numero_personas
    transporte_local = 12.0 * dias * numero_personas
    total = round(transport_total + alojamiento + comida + actividades + transporte_local, 2)

    return BudgetEstimate(
        total_estimado=total,
        por_persona=round(total / numero_personas, 2),
        desglose={
            "transporte": round(transport_total, 2),
            "alojamiento": round(alojamiento, 2),
            "comida": round(comida, 2),
            "actividades": round(actividades, 2),
            "transporte_local": round(transporte_local, 2),
        },
        dentro_presupuesto=total <= presupuesto,
        margen=round(presupuesto - total, 2),
    )
