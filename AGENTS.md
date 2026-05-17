# AGENTS.md

## Guia para agentes de programacion

- Ejecutar desde esta carpeta con `uvicorn app:app --reload`.
- Mantener datos simulados en `tools/`; no usar APIs externas reales todavia.
- Mantener contratos Pydantic en `models/`.
- Mantener la orquestacion en `agents/planner.py`.
- Mantener FastAPI ligero en `app.py`.
- Usar tipado explicito y funciones pequenas.
