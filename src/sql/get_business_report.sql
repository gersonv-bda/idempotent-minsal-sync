SELECT ano AS 'Año',
    region AS 'Región',
    total_egresos AS 'Total Egresos'
FROM resumen_anual_regional
ORDER BY ano DESC,
    total_egresos DESC;