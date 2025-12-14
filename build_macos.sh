#!/usr/bin/env bash
set -euo pipefail

APP_NAME="ControlLicencias"
ENTRY_SCRIPT="run_app.py"

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt pyinstaller

rm -rf build dist "${APP_NAME}.spec" || true

# En Unix, el separador de --add-data es ':'
python3 -m PyInstaller \
  --noconfirm \
  --clean \
  --name "${APP_NAME}" \
  --add-data "templates:templates" \
  --add-data "padron_data.csv:." \
  --add-data "pdt_data.csv:." \
  "${ENTRY_SCRIPT}"

echo "Build finalizado. Ejecutable en dist/${APP_NAME}/${APP_NAME}"
