# AI Travel Organizer Assistant

Este proyecto es un prototipo de asistente de IA para organizar viajes. Genera planes personalizados a partir de destino, ciudad de origen, fechas, presupuesto, numero de personas e intereses.

## Requisitos

- Python 3.11 o superior.
- Conexion a internet para instalar dependencias y consultar algunas fuentes externas.

## Como ejecutarlo en Mac o Linux

1. Descomprimir la carpeta `travel-agent`.
2. Abrir Terminal dentro de la carpeta.
3. Ejecutar:

```bash
./start.sh
```

4. Abrir en el navegador:

```text
http://127.0.0.1:8000/
```

## Como ejecutarlo en Windows

1. Descomprimir la carpeta `travel-agent`.
2. Abrir PowerShell dentro de la carpeta.
3. Ejecutar:

```powershell
.\start.ps1
```

4. Abrir en el navegador:

```text
http://127.0.0.1:8000/
```

## Ejecucion manual alternativa

Si los scripts no funcionan, ejecutar estos comandos dentro de la carpeta `travel-agent`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

En Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload
```

## Uso

Una vez abierta la pagina, completar el formulario y pulsar `Generar plan de viaje`.

La aplicacion mostrara:

- Resumen del viaje.
- Itinerario dia por dia.
- Direcciones de los lugares recomendados.
- Mapa interactivo con pins.
- Presupuesto estimado.
- Transporte.
- Checklist.
- Fuentes utilizadas.

## Nota academica

El proyecto usa una arquitectura modular con un agente principal (`TravelPlannerAgent`) y subagentes para presupuesto, itinerario y transporte. Algunas estimaciones, como precios de transporte y presupuesto, son aproximadas. Otras partes consultan fuentes publicas como Open-Meteo, Photon/OpenStreetMap y Wikimedia.
