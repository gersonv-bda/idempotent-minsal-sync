import os
import subprocess
import glob


def setup_environment():
    """Asegura que la estructura de carpetas necesaria exista antes de procesar."""
    # Localizamos la raíz del proyecto (un nivel arriba de src/)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(base_dir, ".."))

    # Definimos los directorios requeridos
    directories = [
        "data/raw",
        "data/processed",
        "logs",
        "exports"
    ]

    print("--- CONFIGURANDO ENTORNO ---")
    for folder in directories:
        path = os.path.join(root_dir, folder)
        if not os.path.exists(path):
            os.makedirs(path)
            print(f"✅ Carpeta creada: {folder}")
        else:
            print(f"ℹ️ Carpeta ya existe: {folder}")
    print("----------------------------\n")


def run_batch_process():
    # Buscamos la ruta absoluta de la carpeta data/raw
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_data_path = os.path.abspath(
        os.path.join(base_dir, "..", "data", "raw"))

    # Buscamos todos los CSVs dentro de data/raw/
    files = glob.glob(os.path.join(
        raw_data_path, "**", "*.csv"), recursive=True)

    if not files:
        print(f"⚠️ No se detectaron archivos .csv en {raw_data_path}")
        print("Coloca tus archivos en data/raw/ para comenzar.")
        return

    print(
        f"--- INICIANDO PROCESAMIENTO MAESTRO ({len(files)} archivos detectados) ---")

    for file_path in files:
        # Filtros de archivos basura de sistema (Windows/Mac)
        if "Zone.Identifier" in file_path or os.path.basename(file_path).startswith("._"):
            continue

        print(f"\n>>> PROCESANDO: {os.path.basename(file_path)}")

        try:
            # Ejecutamos pipeline_salud.py que está en la misma carpeta (src/)
            script_path = os.path.join(base_dir, "pipeline_salud.py")

            subprocess.run([
                "python", script_path,
                "-f", file_path,
                "-t", "egresos_minsal"
            ], check=True)
            print(f"[OK] Archivo cargado correctamente.")
        except subprocess.CalledProcessError:
            print(
                f"[ERROR] Falló la carga de {file_path}. Revisa 'logs/pipeline_minsal.log'.")

    print("\n--- PROCESAMIENTO MAESTRO FINALIZADO ---")


if __name__ == "__main__":
    # 1. Preparamos el terreno
    setup_environment()
    # 2. Ejecutamos la carga
    run_batch_process()
