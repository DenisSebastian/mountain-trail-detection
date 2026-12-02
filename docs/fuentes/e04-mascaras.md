# E04 Sensibilidad al umbral de máscara

Campaña `zona_eval_20261126_v1`, ejecución del 27 de noviembre de 2026. Se comparan umbrales 0,30 / 0,50 / 0,70 con prompt trails, confianza de instancia 0,20 y los 84 tiles admitidos en desarrollo. No se entrenan pesos ni se evalúa la reserva propuesta. La referencia sigue siendo OSM+GNSS sin revisión exhaustiva.

## Diseño y ejecución

**Estado:** ejecutado y evaluado en desarrollo. Se conserva máscara **0,50** como configuración provisional para E05. La decisión reproducible está en `E04_decision_v1/decision.json` y `decision.md`.

| Máscara | Cobertura | Concordancia | F1 exploratorio | Longitud sin verificar |
|---|---:|---:|---:|---:|
| 0,30 | 48,31 % | 37,96 % | 42,51 % | 24,63 km |
| 0,50 | 47,21 % | 89,18 % | 61,74 % | 1,56 km |
| 0,70 | 45,58 % | 92,70 % | 61,11 % | 0,94 km |

Respecto de 0,50, máscara 0,30 aumenta cobertura 1,10 pp (IC 95 % [−0,55; +2,92]) y reduce F1 19,23 pp (IC [−27,65; −9,94]). No alcanza el aumento de recuperación prefijado y su concordancia cae ampliamente.

Máscara 0,70 reduce cobertura 1,63 pp (IC [−3,44; −0,37]) y aumenta concordancia 3,52 pp (IC [+0,19; +7,01]). El cambio de F1 es −0,63 pp (IC [−2,30; +0,76]), sin mejora concluyente bajo este procedimiento.

El control de anidamiento dio cero violaciones en los 84 tiles. La inferencia tomó 276,37 s para 0,30 y 273,61 s para 0,70; los mosaicos tomaron 3,97 y 3,95 s respectivamente. Las áreas propuestas fueron 0,420 / 0,115 / 0,085 km²: su fuerte variación no equivale a variar en la misma proporción los caminos recuperados.

Las configuraciones 0,30 y 0,70 se prepararon en E03 y se conservan en `E04_preparacion_v1`. La máscara 0,50 y su evaluación se reutilizan de E03 validado; no hay nueva inferencia para esa variante.

El ejecutor compara las entradas y el modelo de cada configuración contra E03, comprueba los umbrales efectivos y verifica la presencia de una salida por tile y prompt. Las inferencias nuevas se ejecutan secuencialmente en CPU, float32, 8 hilos y con la revisión congelada de SAM. Los tiempos de 0,30 y 0,70 corresponden a una medición por configuración; el tiempo original de E03 incluía cuatro prompts y no es un benchmark equivalente.

El evaluador mantiene resolución de ejes 2 m, cierre 1 px y mínimo aislado 20 m. Recorta la máscara en resolución nativa antes de agregar por máximo y calcula distancias usando solamente muestras de desarrollo. La tolerancia principal sigue siendo 10 m, con curvas a 5/10/15/20/30 m.

## Comandos reproducibles

Desde la raíz del proyecto:

```bash
python/.venv/bin/python python/run_optimization_masks.py --campaign outputs/optimizacion/zona_eval_20261126_v1
python/.venv/bin/python python/summarize_optimization_masks.py --campaign outputs/optimizacion/zona_eval_20261126_v1
```

El primer comando es reanudable: conserva configuraciones, código usado, logs, tiempos, hashes y estado. Un cambio de dependencias impide mezclar ejecuciones. Las salidas históricas de E03 no se modifican. Los archivos `.pending` de una evaluación interrumpida se preservan antes de reintentar.

## Controles y productos

- `E04_mascaras_v1/estado.json`: estado, dependencias y hashes de productos, incluidas las carpetas externas de inferencia.
- `E04_mascara_030_trails_v1/inferencia` y `E04_mascara_070_trails_v1/inferencia`: máscaras nativas, instancias, revisiones visuales y run.json.
- `E04_mascaras_v1/anidamiento.json`: control por tile de que 0,70 está contenida en 0,50 y ésta en 0,30, con grilla y NoData idénticos. Este control se realiza antes de cierre y esqueletización; no implica anidamiento de los ejes procesados.
- `E04_mascaras_v1/comparacion.csv` y `comparacion.json`: métricas y diferencias en puntos porcentuales respecto de 0,50.
- `E04_analisis_v1/comparacion_pareada.json`: IC del 95 % para diferencias de cobertura, concordancia y F1, remuestreando los mismos bloques de 500 m, 1000 veces y semilla 42.
- `E04_analisis_v1/bloques_*.csv`: contribuciones de referencia y predicción usadas para reproducir los IC.
- `E04_analisis_v1/sensibilidad_mascara.tif`: mapa nativo en desarrollo; 0 = ninguna detección, 1 = sólo 0,30, 2 = 0,30 y 0,50, 3 = las tres, 255 = fuera de dominio.
- `E04_analisis_v1/leyenda_sensibilidad.json`: superficie de cada categoría, expresada como propuestas de segmentación, sin validación de área real de caminos.

## Interpretación y decisión

La comparación se evalúa contra 0,50 antes de elegir por ranking. El objetivo operativo del plan es aumentar recuperación al menos 3 pp con pérdida de concordancia no mayor a 2 pp para preselección auxiliar; la promoción científica requiere precisión revisada y control de conexiones. Una variación pequeña del F1, o un intervalo que incluya cero, no obliga a cambiar la base.

Los intervalos son exploratorios, condicionales a esta zona y GT; no incluyen incertidumbre de anotación ni corrigen comparaciones múltiples. La longitud sin verificar no equivale a falsos positivos. Una máscara mayor tampoco prueba más caminos recuperados. La decisión y cifras finales están registradas junto a la actividad E04 y en esta guía.

Pruebas del código: `python/.venv/bin/python -m unittest discover -s python -p 'test_*.py'`. Incluyen controles de factores fijos, rechazo de máscaras no anidadas, referencia idéntica entre bloques del bootstrap y los controles previos de aislamiento espacial y bordes.
