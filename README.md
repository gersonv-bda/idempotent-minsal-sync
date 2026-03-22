# 🏥 Pipeline de Datos: Egresos Hospitalarios MINSAL Chile (ETL + EDA)

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Pandas](https://img.shields.io/badge/pandas-3.0.1-orange.svg)
![SQLAlchemy](https://img.shields.io/badge/sqlalchemy-2.0.48-red.svg)

## 📋 Descripción

Este proyecto implementa un **Pipeline ETL (Extraction, Transformation, Loading)** transaccional e idempotente para consolidar los registros anuales de egresos hospitalarios del Ministerio de Salud (MINSAL) de Chile entre 2018 y 2020. El objetivo es centralizar datos crudos, limpios y validados en una base de datos SQLite para análisis epidemiológicos y de gestión.

## ⭐ Características Destacadas

* **ETL Resiliente:** Procesa archivos CSV con diferentes encodings (`utf-8`, `latin-1`) y separadores (`,` o `;`).
* **Calidad de Datos Estricta:** Implementa un **"Contrato de Datos"** que valida esquemas, tipos y filtra registros ruidosos (caracteres `*` o ``) antes de la carga.
* **Persistencia Transaccional:** Utiliza `SQLAlchemy` con `engine.begin()` para asegurar operaciones atómicas (**rollback automático** en caso de error).
* **Idempotencia:** Evita la duplicidad de datos al verificar la existencia de registros anuales antes del procesamiento.
* **Maestro de Carga (`batch_loader`):** Orquesta la carga secuencial de múltiples años automáticamente.
* **EDA Incluido:** Contiene un Notebook de análisis exploratorio para obtener métricas clave inmediatas.

## 🛠️ Estructura del Proyecto

```text
├── data/
│   ├── raw/                 # Datos originales (Ignorados por Git)
│   └── processed/           # Base de datos SQLite consolidada (Ignorada por Git)
├── notebooks/               # Análisis Exploratorio de Datos (EDA)
├── src/                     # Código fuente del Pipeline (ETL)
│   ├── pipeline_salud.py    # Core del Pipeline
│   └── batch_loader.py      # Orquestador Maestro
├── requirements.txt         # Dependencias
└── README.md                # Esta guía
```

## 🚀 Cómo Empezar

### Prerrequisitos
* **Python 3.12+**
* Acceso a los archivos CSV de egresos del MINSAL (ver sección Datos).

### Instalación

1.  **Clona el repositorio:**
```bash
    git clone https://github.com/tu-usuario/proyecto_minsal_chile.git
    cd proyecto_minsal_chile
```

2.  **Crea y activa el entorno virtual:**
```bash
    python3 -m venv venv 
    source venv/bin/activate
```

3.  **Instala las dependencias:**
```bash
    pip install -r requirements.txt
```

### Uso

1. Coloca los archivos CSV crudos en `data/raw/` siguiendo la estructura esperada (ej: `data/raw/EGRESOS_2020/archivo.csv`).

2. **Ejecuta el cargador maestro** para procesar todos los años automáticamente:
    python src/batch_loader.py

3. Revisa los logs en `logs/pipeline_minsal.log` para confirmar el éxito de la operación.

## 📊 Análisis Exploratorio (EDA)

Una vez completada la carga, abre el notebook en `notebooks/01_eda_egresos_minsal.ipynb` para visualizar métricas clave como:
* Total de egresos por año.
* Distribución demográfica (Grupo Etario).
* Top 5 de diagnósticos más frecuentes.

## 👤 Autor
* **Gerson A. Vázquez** - [Mi GitHub](https://github.com/gersonv-bda)

---
*Este proyecto es una simulación de ingeniería de datos y no representa un producto oficial del MINSAL.*