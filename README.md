# Control Licencias – Guía de instalación y empaquetado

Aplicación web (FastAPI + Jinja) para gestionar licencias a partir de archivos CSV (`padron_data.csv` y `pdt_data.csv`).

Este documento explica cómo:
- Ejecutar en modo desarrollo.
- Generar ejecutables standalone (Windows/macOS/Linux) con PyInstaller.
- Crear un instalador para Windows con Inno Setup.
- Ejecutar como servicio web con Docker.

---

## 1) Requisitos
- Python 3.10+ (solo si vas a ejecutar en desarrollo o construir el binario).
- Windows/macOS/Linux según tu plataforma.
- Inno Setup (opcional) si quieres generar un instalador .exe en Windows.
- Docker (opcional) si quieres ejecutar la app en contenedor.

Los scripts de build instalan automáticamente PyInstaller y dependencias de Python.

---

## 2) Ejecutar en desarrollo
1. Instala dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecuta el servidor (puerto 8000):
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
3. Abre el navegador en: http://localhost:8000

Asegúrate de tener `padron_data.csv` y `pdt_data.csv` en la carpeta raíz del proyecto. Puedes cargar/actualizar CSV desde la ruta /upload.

---

## 3) Ejecutable standalone con PyInstaller
La app incluye un wrapper `run_app.py` que:
- Ajusta rutas para `templates/` y CSVs en modo empaquetado.
- Copia datos iniciales a una carpeta de datos por usuario.
- Abre el navegador automáticamente.

### Windows
1. Ejecuta el script de build:
   ```bat
   build_windows.bat
   ```
2. Resultado:
   - Ejecutable: `dist\ControlLicencias\ControlLicencias.exe`
3. Doble clic para iniciar. Se abrirá http://127.0.0.1:8000

### macOS
1. Da permisos y ejecuta el build:
   ```bash
   chmod +x build_macos.sh
   ./build_macos.sh
   ```
2. Resultado: `dist/ControlLicencias/ControlLicencias`
3. Notas macOS: Gatekeeper puede bloquear binarios no firmados. Abre con clic derecho → Abrir (o firma/notariza si lo vas a distribuir).

### Linux
1. Ejecuta el build:
   ```bash
   chmod +x build_linux.sh
   ./build_linux.sh
   ```
2. Resultado: `dist/ControlLicencias/ControlLicencias`

---

## 4) Instalador para Windows (Inno Setup)
1. Primero genera el ejecutable con `build_windows.bat`.
2. Instala Inno Setup y abre `installer.iss`.
3. Compila el script. Se generará un instalador en la carpeta `installer/` (por defecto `ControlLicencias-Setup.exe`).

El instalador copia el contenido de `dist\ControlLicencias` a `C:\Program Files\ControlLicencias` y crea accesos directos.

---

## 5) Directorio de datos (persistencia)
Para evitar permisos de administrador, el ejecutable usa un directorio de datos por usuario:
- Windows: `%LOCALAPPDATA%\ControlLicencias\`
- macOS: `~/Library/Application Support/ControlLicencias/`
- Linux: `~/.local/share/ControlLicencias/`

En esa carpeta se almacenan/copian (si no existen):
- `templates/`
- `padron_data.csv`
- `pdt_data.csv`

Puedes actualizar los CSV desde la interfaz en `/upload`, o reemplazarlos manualmente en dichos directorios. La app recarga datos tras la carga de archivos.

---

## 6) Ejecutar con Docker (opción web)
Construir la imagen:
```bash
docker build -t control-licencias .
```
Ejecutar mapeando puertos y (opcional) volúmenes para persistencia de CSVs:
```bash
docker run --rm -p 8000:8000 \
  -v $(pwd)/data/padron_data.csv:/app/padron_data.csv \
  -v $(pwd)/data/pdt_data.csv:/app/pdt_data.csv \
  control-licencias
```
Abre http://localhost:8000

---

## 7) Solución de problemas
- Puerto en uso (8000): cierra el proceso que lo usa o edita el puerto:
  - Desarrollo: cambia `--port` en el comando de `uvicorn`.
  - Ejecutable: edita `run_app.py` (variable `port`) y vuelve a compilar.
- Carga de CSV falla: asegúrate de que los archivos sean `.csv` con codificación latin-1 y estructura válida.
- macOS bloquea el ejecutable: usa clic derecho → Abrir, o firma/notariza para distribución.

---

## 8) Estructura relevante
```
main.py            # FastAPI app
services.py        # Carga/búsqueda en CSV
models.py          # Modelos Pydantic
run_app.py         # Wrapper para ejecutable PyInstaller
requirements.txt   # Dependencias
build_windows.bat  # Build Windows
build_macos.sh     # Build macOS
build_linux.sh     # Build Linux
installer.iss      # Script Inno Setup para instalador Windows
Dockerfile         # Imagen Docker
templates/         # Plantillas Jinja2
*.csv              # Datos (padron y pdt)
```

---

## 9) Seguridad y datos
- Los CSV se almacenan localmente. Haz copias de seguridad periódicas.
- La app no expone autenticación. Si la publicas, ponla detrás de una red segura o añade autenticación.

---

## 10) Soporte
Si necesitas personalizar el instalador (icono, nombre, firma de código, MSI con WiX) o cambiar rutas/puertos, indícalo y ajustamos los scripts.
