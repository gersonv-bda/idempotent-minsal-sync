-- 1. Crear tablas de métricas si no existen
CREATE TABLE IF NOT EXISTS resumen_anual_regional (
    ano INTEGER,
    region TEXT,
    total_egresos INTEGER,
    PRIMARY KEY (ano, region)
);
CREATE TABLE IF NOT EXISTS ranking_diagnosticos_etario (
    codigo_cie10 TEXT,
    grupo_edad TEXT,
    total_casos INTEGER,
    PRIMARY KEY (codigo_cie10, grupo_edad)
);
-- Limpiamos antes de insertar para evitar duplicados si re-procesas
DELETE FROM resumen_anual_regional;
DELETE FROM ranking_diagnosticos_etario;
-- 2. Actualizar Resumen Temporal y Territorial
INSERT INTO resumen_anual_regional (ano, region, total_egresos)
SELECT ANO_EGRESO,
    REGION,
    COUNT(*)
FROM egresos_minsal
GROUP BY ANO_EGRESO,
    REGION;
-- 3. Actualizar Ranking de Diagnósticos por Grupo Etario
INSERT INTO ranking_diagnosticos_etario (codigo_cie10, grupo_edad, total_casos)
SELECT DIAGNOSTICO,
    GRUPO_EDAD,
    COUNT(*)
FROM egresos_minsal
GROUP BY DIAGNOSTICO,
    GRUPO_EDAD;