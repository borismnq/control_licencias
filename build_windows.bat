@echo off
setlocal ENABLEEXTENSIONS ENABLEDELAYEDEXPANSION

REM ====== Config ======
set APP_NAME=ControlLicencias
set ENTRY_SCRIPT=run_app.py

REM Detect Python
where python >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
  echo Python no esta en PATH. Por favor instale Python 3.10+.
  exit /b 1
)

REM Install build deps
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

REM Clean previous build
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist %APP_NAME%.spec del /q %APP_NAME%.spec

REM Build with PyInstaller
python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --name "%APP_NAME%" ^
  --add-data "templates;templates" ^
  --add-data "padron_data.csv;." ^
  --add-data "pdt_data.csv;." ^
  %ENTRY_SCRIPT%

if %ERRORLEVEL% NEQ 0 (
  echo Error durante el build.
  exit /b 1
)

echo Build finalizado. Ejecutable en dist\%APP_NAME%\%APP_NAME%.exe

echo.
echo Opcional: generar instalador con Inno Setup (requiere Inno Setup instalado)
echo   1) Abra Inno Setup Compiler y compile el archivo installer.iss

echo Hecho.
