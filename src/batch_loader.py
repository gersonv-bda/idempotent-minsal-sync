import os
import subprocess
import glob


def run_batch_process():
    # Buscamos la ruta absoluta de la carpeta data/raw partiendo desde donde está este script
    base_dir = os.path.dirname(__file__)
    raw_data_path = os.path.abspath(
        os.path.join(base_dir, "..", "data", "raw"))

    # Buscamos todos los CSVs dentro de data/raw/
    files = glob.glob(os.path.join(
        raw_data_path, "**", "*.csv"), recursive=True)

    print(
        f"--- INICIANDO PROCESAMIENTO MAESTRO ({len(files)} archivos detectados) ---")

    for file_path in files:
        if "Zone.Identifier" in file_path or os.path.basename(file_path).startswith("._"):
            continue

        print(f"\n>>> PROCESANDO: {file_path}")

        try:
            # Importante: ejecutamos pipeline_salud.py que está en la misma carpeta (src/)
            script_path = os.path.join(base_dir, "pipeline_salud.py")

            result = subprocess.run([
                "python", script_path,
                "-f", file_path,
                "-t", "egresos_minsal"
            ], check=True)
            print(f"[OK] Archivo cargado correctamente.")
        except subprocess.CalledProcessError:
            print(
                f"[ERROR] Falló la carga de {file_path}. Revisa 'pipeline_minsal.log'.")

    print("\n--- PROCESAMIENTO MAESTRO FINALIZADO ---")


if __name__ == "__main__":
    run_batch_process()
