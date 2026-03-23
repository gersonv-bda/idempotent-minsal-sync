# 🏥 Pipeline de Datos: Egresos Hospitalarios MINSAL Chile (ETL Automático + SQL Data Mart)

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Pandas](https://img.shields.io/badge/pandas-3.0.1-orange.svg)
![SQLAlchemy](https://img.shields.io/badge/sqlalchemy-2.0.48-red.svg)
![Watchdog](https://img.shields.io/badge/watchdog-Event%20Driven-green.svg)

## 📋 Descripción

Este proyecto implementa un **Pipeline ETL (Extraction, Transformation, Loading)** automatizado y orientado a eventos (Event-Driven) para procesar los registros de egresos hospitalarios del Ministerio de Salud (MINSAL) de Chile. Evolucionado de un script estático a un ecosistema dinámico, el sistema "escucha" la llegada de nuevos archivos, los limpia, actualiza un Data Mart en SQLite y genera reportes ejecutivos listos para la toma de decisiones.

## ⭐ Características Destacadas

* **Procesamiento Autónomo (Watcher):** Utiliza `Watchdog` para monitorear directorios de forma recursiva, detonando el pipeline automáticamente al detectar nuevos archivos CSV.
* **Capa de Inteligencia (Data Mart):** Arquitectura SQL pura (`update_data_mart.sql`) que transforma cientos de miles de registros crudos en agregaciones regionales anuales.
* **Entregables Automáticos:** Generación de un reporte estratégico final (`exports/reporte_ejecutivo_minsal.csv`) al concluir el ciclo de carga.
* **Ciclo de Vida de Datos:** Gestión automatizada de archivos, moviendo los datos procesados a una bóveda histórica (`data/archive/`) para mantener el entorno limpio.
* **Calidad y Resiliencia:** Contratos de datos estrictos, manejo de encodings complejos (`latin-1`) y persistencia transaccional (rollback automático) mediante SQLAlchemy.

## 🛠️ Estructura del Proyecto

```text
├── data/
│   ├── raw/                 # Zona de aterrizaje para nuevos CSV (Monitoreada)
│   ├── archive/             # Bóveda histórica de CSVs procesados (Ignorada por Git)
│   └── processed/           # Base de datos SQLite y Data Mart (Ignorada por Git)
├── exports/                 # Reportes ejecutivos generados automáticamente
├── notebooks/               # Análisis Exploratorio de Datos (EDA)
├── src/                     # Código fuente del Pipeline
│   ├── pipeline_salud.py    # Core del motor ETL
│   ├── watcher.py           # Centinela de automatización (Event Handler)
│   ├── batch_loader.py      # Orquestador de cargas masivas históricas
│   └── sql/                 # Lógica de negocio (Data Mart y Reportes)
├── requirements.txt         # Dependencias
└── README.md                # Esta guía
```

## 🚀 Cómo Empezar

### Prerrequisitos
- Python 3.12+

### Instalación
Clona el repositorio y activa el entorno virtual:
```bash
git clone https://github.com/tu-usuario/proyecto_minsal_chile.git
cd proyecto_minsal_chile
python3 -m venv venv 
source venv/bin/activate
```

Instala las dependencias:
```bash
pip install -r requirements.txt
```

### Uso: El Modo Automático
Inicia el centinela en tu terminal:
```bash
python src/watcher.py
```
1. Arrastra cualquier archivo CSV del MINSAL a la carpeta `data/raw/` (incluso dentro de subcarpetas)
2. Observa la terminal: el sistema procesará los datos, actualizará la base de datos y dejará un archivo consolidado en la carpeta `exports/`
3. El CSV original se moverá a `data/archive/`

## 📊 Análisis Exploratorio (EDA)
El proyecto incluye un notebook en `notebooks/01_eda_egresos_minsal.ipynb` para profundizar en el análisis estadístico de los datos consolidados.

## 👤 Autor
**Gerson A. Vázquez** - [Mi GitHub](https://github.com/gersonv-bda)

---
*Este proyecto es una simulación de ingeniería de datos y no representa un producto oficial del MINSAL.*