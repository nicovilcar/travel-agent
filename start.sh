#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

if command -v python3.11 >/dev/null 2>&1; then
  PYTHON_CMD="python3.11"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD="python3"
else
  echo "Python 3.11 o superior no esta instalado."
  exit 1
fi

if [ ! -d ".venv" ]; then
  "$PYTHON_CMD" -m venv .venv
fi

source .venv/bin/activate
pip install -r requirements.txt

echo ""
echo "Aplicacion lista en: http://127.0.0.1:8000/"
echo "Para apagarla, pulsa Control + C."
echo ""

uvicorn app:app --reload
