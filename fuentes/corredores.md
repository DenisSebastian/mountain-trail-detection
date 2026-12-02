# GT raster de corredores y comparación de máscaras

Se conserva el GT vectorial y se generan tres referencias de ancho supuesto: 2, 4 y 8 m de ancho total, usando buffer de 1, 2 y 4 m a cada lado del eje. El ancho de 4 m es provisional, no medido en terreno. El tamaño de píxel es 0,5 m en todos los casos, alineado con las máscaras SAM y limitado al dominio válido de zona_eval. Rasterización por centro de píxel; 1 corredor, 0 fuera del corredor (negativo no validado), 255 fuera de dominio.

La evaluación lineal anterior usaba tolerancia de 10 m: no requería coincidencia exacta píxel-línea. Esta evaluación nueva mide superficies; no se deben comparar directamente sus porcentajes con los lineales. No se volvió a ejecutar SAM, ni se aplicó cierre, esqueletización o filtro de componentes.

Se comparan las máscaras originales de confianza 0,20 / 0,35 / 0,50. Se mantienen bloques espaciales de 2 km y semilla 42. En el CSV se incluyen ajuste, prueba y total; los indicadores se guardan como fracciones. Cobertura de corredor = intersección / GT; concordancia de área = intersección / predicción; Dice = 2 intersección / (GT + predicción); IoU = intersección / unión. No se calcularon intervalos ni significancia en esta prueba.

El GT no es exhaustivo y su ancho es supuesto: estos son indicadores de concordancia con corredores, no una medida definitiva de precisión de máscaras. Una detección fuera del corredor puede corresponder a un camino no anotado o a un error de posición/ancho. No seleccionar el ancho por el mayor Dice: medir anchos y desplazamientos en una muestra y fijar el protocolo antes de futuros ajustes. Para una evaluación de segmentación más firme, anotar polígonos y fondo de forma exhaustiva en subzonas, con áreas ambiguas ignoradas, y reservar otra zona de prueba.

- `informe.html`: método, resultados, limitaciones y recomendaciones.
- `gt_ancho4m_pixel05m.tif`: referencia provisional; 2 m a cada lado del eje.
- `gt_ancho2m_pixel05m.tif`, `gt_ancho8m_pixel05m.tif`: sensibilidad de ancho.
- Archivos QML: estilos para QGIS.
- `comparacion_area.csv`: resultados de las 27 combinaciones de ancho, confianza y partición.
- `protocolo_resultados.json`: configuración, huellas de insumos y resultados.
- `referencia_gt.gpkg` y `zona_eval.*`: copias de los insumos vectoriales.
- `evaluate_raster_corridors.py`: copia del script utilizado; ejecutar el de `python/` desde la raíz del repositorio.

Las referencias raster también están en `outputs/gt_lineas/raster/`. Para regenerarlas y repetir las métricas con los insumos actuales:

```bash
python/.venv/bin/python python/evaluate_raster_corridors.py
```

La orden reemplaza las salidas de este experimento con los insumos vigentes. Antes de cambiar la zona, conservar una copia del experimento si se necesita comparar versiones históricas. El GeoPackage vectorial original no se modifica.
