import os
import sys
import shutil
import webbrowser
import uvicorn

def _user_data_dir(app_name: str) -> str:
    """Return a writable per-user data directory for the app.
    Windows: %LOCALAPPDATA%/AppName
    macOS: ~/Library/Application Support/AppName
    Linux: ~/.local/share/AppName
    """
    home = os.path.expanduser("~")
    if sys.platform.startswith("win"):
        base = os.getenv("LOCALAPPDATA") or os.getenv("APPDATA") or home
        return os.path.join(base, app_name)
    elif sys.platform == "darwin":
        return os.path.join(home, "Library", "Application Support", app_name)
    else:
        return os.path.join(home, ".local", "share", app_name)

# En entorno empaquetado con PyInstaller, los recursos viven en sys._MEIPASS (temporal y de solo lectura).
# Para permitir que los CSV sean persistentes, copiamos recursos a una carpeta "app_data" junto al ejecutable
# y ejecutamos la app usando ese directorio como cwd.


def _bundle_dir() -> str:
    # onefile: sys._MEIPASS existe
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return meipass
    # onedir: usar carpeta del ejecutable
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    # desarrollo: carpeta del archivo fuente
    return os.path.dirname(os.path.abspath(__file__))


def _exe_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _prepare_runtime_dir() -> str:
    bundle = _bundle_dir()
    exe_dir = _exe_dir()

    # En desarrollo, trabajamos directamente en el proyecto
    if not getattr(sys, "frozen", False):
        return exe_dir

    # Usar una carpeta de datos por-usuario para evitar permisos en Program Files
    runtime_dir = _user_data_dir("ControlLicencias")
    templates_src = os.path.join(bundle, "templates")
    templates_dst = os.path.join(runtime_dir, "templates")
    padron_src = os.path.join(bundle, "padron_data.csv")
    pdt_src = os.path.join(bundle, "pdt_data.csv")
    padron_dst = os.path.join(runtime_dir, "padron_data.csv")
    pdt_dst = os.path.join(runtime_dir, "pdt_data.csv")

    os.makedirs(runtime_dir, exist_ok=True)

    # Copiar templates si no existen
    if os.path.isdir(templates_src) and not os.path.exists(templates_dst):
        shutil.copytree(templates_src, templates_dst)

    # Copiar CSVs iniciales solo si no existen (preserva datos del usuario)
    if os.path.exists(padron_src) and not os.path.exists(padron_dst):
        shutil.copy2(padron_src, padron_dst)
    if os.path.exists(pdt_src) and not os.path.exists(pdt_dst):
        shutil.copy2(pdt_src, pdt_dst)

    return runtime_dir


def main():
    runtime_dir = _prepare_runtime_dir()
    os.chdir(runtime_dir)

    # Importar la app después de fijar cwd para asegurar rutas relativas correctas
    from main import app as fastapi_app

    host = "127.0.0.1"
    port = 8000

    # Abrir el navegador automáticamente después de iniciar
    url = f"http://{host}:{port}"
    try:
        # Abrir de forma diferida para dar tiempo a que el servidor arranque
        webbrowser.open_new_tab(url)
    except Exception:
        pass

    # Ejecutar en modo producción (sin reload)
    uvicorn.run(fastapi_app, host=host, port=port, reload=False, log_level="info")


if __name__ == "__main__":
    main()
