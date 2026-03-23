import time
import os
import subprocess
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Rutas
RAW_DIR = "data/raw"
ARCHIVE_DIR = "data/archive"

# Configurar logs para el watcher también
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - Watcher - %(message)s')


class NewFileHandler(FileSystemEventHandler):
    def on_created(self, event):
        # Filtramos para reaccionar solo a archivos .csv reales
        if not event.is_directory and event.src_path.endswith('.csv'):
            file_path = event.src_path
            filename = os.path.basename(file_path)

            logging.info(f"🚀 Nuevo archivo detectado: {file_path}")

            try:
                # Ejecutamos el pipeline
                # Nota: Usamos 'python3' o 'python' según tu entorno
                subprocess.run(
                    ["python3", "src/pipeline_salud.py", "-f", file_path], check=True)

                # Mover a archivo histórico
                os.makedirs(ARCHIVE_DIR, exist_ok=True)
                dest_path = os.path.join(ARCHIVE_DIR, filename)

                # Si el archivo ya existe en archive, le ponemos un timestamp para no sobrescribir
                if os.path.exists(dest_path):
                    dest_path = os.path.join(
                        ARCHIVE_DIR, f"{int(time.time())}_{filename}")

                os.rename(file_path, dest_path)
                logging.info(f"📦 Procesado y movido a: {dest_path}")

            except subprocess.CalledProcessError as e:
                logging.error(f"❌ Error al procesar {filename}: {e}")


if __name__ == "__main__":
    # Aseguramos que la carpeta de entrada existe
    os.makedirs(RAW_DIR, exist_ok=True)

    event_handler = NewFileHandler()
    observer = Observer()

    # RECURSIVE=TRUE para vigilar subcarpetas
    observer.schedule(event_handler, RAW_DIR, recursive=True)

    logging.info(
        f"👀 Centinela activo en '{RAW_DIR}' (modo recursivo). Ctrl+C para salir.")
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Centinela detenido.")
    observer.join()
