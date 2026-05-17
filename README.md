# Travel Agent API

API FastAPI que genera planes de viaje personalizados con agentes modulares y datos simulados.
Ahora combina datos reales de internet con fallbacks locales para que la app siga funcionando si una API publica falla.

## Instalacion

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecucion

```bash
uvicorn app:app --reload
```

Abre `http://127.0.0.1:8000/docs` en el navegador.

Para usar la interfaz sencilla, abre:

```text
http://127.0.0.1:8000/
```

## APIs reales integradas

- Open-Meteo Geocoding API: coordenadas reales de origen y destino.
- Open-Meteo Forecast API: clima real disponible en la ventana de forecast.
- Wikimedia / MediaWiki API: busqueda de informacion real de lugares y guias de viaje.
- Photon / OpenStreetMap: geocodificacion de ubicaciones del itinerario para pintar pins.
- Leaflet + OpenStreetMap tiles: mapa interactivo en la interfaz.

Los precios de transporte siguen siendo estimaciones calculadas con distancia real, porque vuelos y trenes con disponibilidad/precio en tiempo real normalmente requieren proveedores con API key.

## Request

```json
{
  "destino": "Roma",
  "ciudad_origen": "Madrid",
  "fechas": "10-15 julio",
  "presupuesto": 800,
  "intereses": ["historia", "comida"],
  "numero_personas": 2
}
```

## Response

La respuesta incluye `resumen_viaje`, `presupuesto_estimado`, `itinerario_dia_por_dia`, `recomendaciones`, `checklist`, `clima_estimado` y `transporte`.
