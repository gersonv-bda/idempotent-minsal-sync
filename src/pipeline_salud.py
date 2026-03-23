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
os.makedirs("logs", exist_ok=True)
os.makedirs("exports", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/pipeline_minsal.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DATA_CONTRACT = {
    'ANO_EGRESO': 'int64',
    'REGION': 'object',
    'ID_PACIENTE': 'int64',
    'GRUPO_EDAD': 'object',
    'DIAGNOSTICO': 'object',
    'SEXO': 'object'
}

COLUMN_MAPPING = {
    'DIAG1': 'DIAGNOSTICO',
    'GRUPO_EDAD': 'GRUPO_EDAD',
    'SEXO': 'SEXO',
    'ANO_EGRESO': 'ANO_EGRESO',
    'GLOSA_REGION_RESIDENCIA': 'REGION'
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
    match = re.search(r'(\d{4})', filename)
    if not match:
        match = re.search(r'(\d{4})', path)
    if not match:
        raise ValueError(f"No se halló año (YYYY) en la ruta: {path}")
    return int(match.group(1))


def load_sql_query(filename):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sql_path = os.path.join(base_dir, "sql", filename)
    with open(sql_path, 'r', encoding='utf-8') as file:
        return file.read()

# ==========================================
# 3. NÚCLEO ETL
# ==========================================


def process_etl(df, expected_year):
    start_time = time.time()
    df.columns = df.columns.str.strip().str.upper()
    df = df.rename(columns=COLUMN_MAPPING)

    if 'ID_PACIENTE' not in df.columns:
        df['ID_PACIENTE'] = range(1, len(df) + 1)

    missing_cols = [c for c in DATA_CONTRACT.keys() if c not in df.columns]
    for c in missing_cols:
        df[c] = 0 if DATA_CONTRACT[c] == 'int64' else "NO INFORMADO"

    df = df[list(DATA_CONTRACT.keys())].copy()
    df.fillna("NO INFORMADO", inplace=True)

    # CORRECCIÓN: Usamos 'REGION' en lugar de 'ESTABLECIMIENTO'
    cols_criticas = ['DIAGNOSTICO', 'GRUPO_EDAD', 'ANO_EGRESO', 'REGION']
    for col in cols_criticas:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace(["*", ""], "NO INFORMADO")

    for col, dtype in DATA_CONTRACT.items():
        if dtype == 'int64':
            df[col] = pd.to_numeric(
                df[col], errors='coerce').fillna(0).astype('int64')

    if not df.empty:
        most_freq_year = df['ANO_EGRESO'].mode()[0]
        if most_freq_year != expected_year:
            raise ValueError(
                f"Inconsistencia: Archivo {expected_year} vs Datos {most_freq_year}")

    logger.info(
        f"ETL Exitoso: {len(df)} registros procesados en {time.time() - start_time:.2f}s")
    return df

# ==========================================
# 4. PERSISTENCIA Y REPORTING
# ==========================================


def update_data_mart(conn):
    logger.info("Actualizando Data Mart (Tablas Agregadas)...")
    query = load_sql_query("update_data_mart.sql")
    for statement in query.split(';'):
        if statement.strip():
            conn.execute(text(statement.strip() + ";"))


def save_to_db(df, engine, table):
    if df.empty:
        return
    try:
        with engine.begin() as conn:
            df.to_sql(table, conn, if_exists='append',
                      index=False, method='multi', chunksize=5000)
            if table == 'egresos_minsal':
                update_data_mart(conn)
        logger.info(f"Persistencia completada para tabla {table}.")
    except SQLAlchemyError as e:
        logger.critical(f"Fallo en DB: {e}")
        raise


def generate_business_report(engine):
    logger.info("Generando reporte estratégico final...")
    try:
        query = load_sql_query("get_business_report.sql")
        df_report = pd.read_sql(text(query), engine)
        output_path = "exports/reporte_ejecutivo_minsal.csv"
        df_report.to_csv(output_path, index=False, encoding='utf-8-sig')
        logger.info(f"✅ ¡ENTREGABLE GENERADO!: {output_path}")
    except Exception as e:
        logger.error(f"Error al generar el reporte: {e}")

# ==========================================
# 5. EJECUCIÓN
# ==========================================


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", required=True,
                        help="Ruta al archivo CSV")
    parser.add_argument("-t", "--table", default="egresos_minsal")
    args = parser.parse_args()

    try:
        table_name = validate_table_name(args.table)
        target_year = extract_year_from_path(args.file)

        # Ruta robusta a la base de datos
        db_path = os.path.abspath(os.path.join(os.path.dirname(
            __file__), "..", "data", "processed", "salud_chile.db"))
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        engine = create_engine(f"sqlite:///{db_path}")

        # Evitar duplicados
        already_loaded = False
        try:
            with engine.connect() as c:
                q = text(
                    f"SELECT 1 FROM {table_name} WHERE ANO_EGRESO = :y LIMIT 1")
                already_loaded = c.execute(
                    q, {"y": target_year}).fetchone() is not None
        except OperationalError:
            pass

        if already_loaded:
            logger.warning(f"Año {target_year} ya existe en DB. Saltando...")
        else:
            raw_df = pd.read_csv(args.file, sep=None,
                                 engine='python', encoding='latin-1')
            clean_df = process_etl(raw_df, target_year)
            save_to_db(clean_df, engine, table_name)

            # El reporte se genera solo si hubo una carga exitosa
            generate_business_report(engine)

    except Exception as e:
        logger.critical(f"PIPELINE FALLIDO: {e}")
