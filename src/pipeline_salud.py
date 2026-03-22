import pandas as pd
import argparse
import os
import re
import logging
import time
from tqdm import tqdm
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

# ==========================================
# 1. CONFIGURACIÓN Y REGISTRO (LOGGER)
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/pipeline_minsal.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Contratos de Datos
DATA_CONTRACT = {
    'ANO_EGRESO': 'int64',
    'ID_PACIENTE': 'int64',
    'GRUPO_EDAD': 'object',
    'DIAGNOSTICO': 'object',
    'SEXO': 'object'
}

# Traductor
COLUMN_MAPPING = {
    'DIAG1': 'DIAGNOSTICO',
    'GRUPO_EDAD': 'GRUPO_EDAD',
    'SEXO': 'SEXO',
    'ANO_EGRESO': 'ANO_EGRESO'
}

# ==========================================
# 2. UTILIDADES
# ==========================================


def validate_table_name(name):
    if not name or not re.match(r'^[a-zA-Z][a-zA-Z0-9_]{0,63}$', name):
        raise ValueError(f"Nombre de tabla inválido: {name}")
    return name


def extract_year_from_path(path):
    filename = os.path.basename(path)
    match = re.search(r'(\d{4})', filename) or re.search(r'(\d{4})', path)
    if not match:
        raise ValueError(f"No se halló año (YYYY) en la ruta: {path}")
    return int(match.group(1))

# ==========================================
# 3. NÚCLEO ETL (REVISADO Y CORREGIDO)
# ==========================================


def process_etl(df, expected_year, threshold=0.5):
    """Transformación con mapeo dinámico y limpieza selectiva."""
    start_time = time.time()

    # Normalizar encabezados
    df.columns = df.columns.str.strip().str.upper()

    # A. Mapeo (Traducción)
    df = df.rename(columns=COLUMN_MAPPING)

    # B. Generación de ID_PACIENTE
    if 'ID_PACIENTE' not in df.columns:
        df['ID_PACIENTE'] = range(1, len(df) + 1)

    # C. Verificación de Contrato
    missing_cols = [c for c in DATA_CONTRACT.keys() if c not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Faltan columnas críticas tras mapeo: {missing_cols}")

    # Seleccionamos solo las columnas del contrato
    df = df[list(DATA_CONTRACT.keys())].copy()

    # D. LIMPIEZA QUIRÚRGICA (ELIMINADO EL RUIDO DE CARACTERES)
    # Rellenamos nulos genuinos
    df.fillna("NO INFORMADO", inplace=True)

    # Solo limpiamos asteriscos o vacíos en columnas críticas para no dañar textos latinos
    cols_criticas = ['DIAGNOSTICO', 'GRUPO_EDAD', 'ANO_EGRESO']

    for col in cols_criticas:
        if col in df.columns:
            # Limpiamos solo espacios en blanco y convertimos a string con cuidado
            df[col] = df[col].astype(str).str.strip()
            # Reemplazamos el ruido específico (*) y las cadenas vacías reales
            df[col] = df[col].replace(["*", ""], "NO INFORMADO")

    # E. Tipado Final
    for col, dtype in DATA_CONTRACT.items():
        if dtype == 'int64':
            df[col] = pd.to_numeric(
                df[col], errors='coerce').fillna(0).astype('int64')
        # Las columnas 'object' se quedan como están tras la limpieza previa

    # F. Validación de Consistencia de Año
    if not df.empty:
        most_freq_year = df['ANO_EGRESO'].mode()[0]
        if most_freq_year != expected_year:
            raise ValueError(
                f"Inconsistencia: Archivo {expected_year} vs Datos {most_freq_year}")

    duration = time.time() - start_time
    logger.info(
        f"ETL Exitoso: {len(df)} registros procesados en {duration:.2f}s")
    return df

# ==========================================
# 4. PERSISTENCIA
# ==========================================


def save_to_db(df, engine, table):
    """Inserción transaccional con barra de progreso."""
    if df.empty:
        return

    total_rows = len(df)
    chunk_size = 5000

    try:
        with engine.begin() as conn:
            for i in tqdm(range(0, total_rows, chunk_size), desc=f"Cargando {table}"):
                chunk = df.iloc[i: i + chunk_size]
                chunk.to_sql(table, conn, if_exists='append',
                             index=False, method='multi')

        logger.info(
            f"Persistencia completada: {total_rows} registros en '{table}'")
    except SQLAlchemyError as e:
        logger.critical(f"Fallo en DB. Error: {e}")
        raise

# ==========================================
# 5. FLUJO PRINCIPAL
# ==========================================


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", required=True)
    parser.add_argument("-t", "--table", default="egresos_minsal")
    args = parser.parse_args()

    try:
        table_name = validate_table_name(args.table)
        target_year = extract_year_from_path(args.file)

        # Configuración de ruta dinámica para WSL
        script_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.abspath(os.path.join(
            script_dir, "..", "data", "processed", "salud_chile.db"))
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        engine = create_engine(f"sqlite:///{db_path}")

        # Idempotencia
        exists = False
        try:
            with engine.connect() as c:
                query = text(
                    f"SELECT 1 FROM {table_name} WHERE ANO_EGRESO = :y LIMIT 1")
                exists = c.execute(
                    query, {"y": target_year}).fetchone() is not None
        except OperationalError:
            pass

        if exists:
            logger.warning(
                f"Año {target_year} ya detectado en DB. Operación cancelada.")
        else:
            # Carga con codificación original correcta
            raw_df = pd.read_csv(args.file, sep=None,
                                 engine='python', encoding='latin-1')
            clean_df = process_etl(raw_df, target_year)
            save_to_db(clean_df, engine, table_name)

            with engine.connect() as c:
                res = c.execute(text(
                    f"SELECT ANO_EGRESO, COUNT(*) FROM {table_name} GROUP BY ANO_EGRESO")).fetchall()
                print("\n--- ESTADO DE LA BASE DE DATOS ---")
                print(pd.DataFrame(res, columns=['Año', 'Registros']))

    except Exception as e:
        logger.critical(f"PIPELINE FALLIDO: {e}")
