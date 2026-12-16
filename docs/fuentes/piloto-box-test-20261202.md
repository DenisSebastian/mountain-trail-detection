# Piloto de escena ampliada: box-test — escena_box_test_20261202_v1

## Objeto y decisión congelada

Aplicación de D-26 (2 de diciembre de 2026), archivada en `snapshot/resultados_index.qmd`. Candidato `trails` y comparador `paths`; SAM 3 `3c879f39826c281e95690f02c7821c4de09afae7`, CPU float32, 8 hilos. Confianza 0,20; máscara 0,50; tiles 1008 px; p2–p98 global; OR; ejes a 2 m; cierre 1 antes de esqueletizar; mínimo aislado aproximado 20 m; sin reconexión. No se reajustaron parámetros con esta escena.

## Área y materiales comprobados

`insumos/shapes/box-test.shp`: 64.607718 km² geométricos en EPSG:32719; 3.611 veces zona_eval (17.891177 km²). No es todo C16_17: es la escena completa dentro de este polígono. Raster válido realmente procesado: 58.049904 km² (232,199,617 píxeles nativos). La diferencia respecto del área geométrica puede incluir NoData y discretización por centro de píxel.

Fuente: `insumos/pleiades/C16_17.tif`, tres bandas uint16, NoData 65535, EPSG:32719. Recorte nuevo de 20032 × 16000 celdas de archivo de 0,5 m. La resolución efectiva, la exactitud posicional y el orden RGB no están verificados. Los seis índices MS del proveedor declaran 2 m; su vínculo con el mosaico no está documentado. Los canales 1/2/3 son la asignación provisional usada por el proyecto; la grilla de ejes de 2 m es un parámetro de procesamiento.

Se generaron de nuevo 361 PNG. El recorte coincide píxel a píxel con el histórico y todos los PNG son idénticos por SHA-256: preparación transferida sin cambio. Límites por banda: bajos [234.0, 313.0, 407.0], altos [728.0, 663.0, 672.0]; estimados en muestra regular de hasta 1024 × 1024, no percentiles exhaustivos del raster. Solape solicitado: 128 px; efectivo X [143, 144] px, Y [175, 176] px. Cobertura de píxeles válidos por tiles: 100.0 %. Cero píxeles válidos fuera del AOI; cero tiles fallidos. En mosaicos se comprobó NoData idéntico al soporte del recorte, sin convertir datos faltantes en fondo.

## Productos lineales y resultados descriptivos

| Prompt | Tiles positivos | Instancias¹ | % área válida | Líneas | Longitud km (2) | Componentes | Extremos | Bifurcaciones |
|---|---|---|---|---|---|---|---|---|
| trails | 103 | 290 | 1.295 % | 1160 | 72.799 | 216 | 811 | 503 |
| paths | 135 | 1646 | 2.572 % | 3420 | 147.307 | 475 | 2095 | 1581 |

¹ Instancias sumadas entre tiles: pueden duplicarse por solape. No son caminos únicos. ² Longitud geométrica 2D de aristas, en kilómetros; el número de aristas depende de bifurcaciones y extremos, no equivale al número de rutas. Componentes y bifurcaciones describen el esqueleto geométrico propuesto.

Salida principal: `redes/trails/red.gpkg`, capa **aristas** de tipo **LineString**, capa **nodos** de tipo Point; EPSG:32719, sin simplificar ni añadir enlaces. Incluye `run_id`, `prompt`, `review`, identificadores de extremos, componente y longitud. Comparador: `redes/paths/red.gpkg`. Copias de líneas GeoJSON en WGS84: `redes/*/caminos_senderos.geojson`. Se conservan máscaras nativas `mosaicos/*.tif`, ejes a 2 m `redes/*/eje.tif`, máscaras por tile, overlays y láminas en `inferencia/`.

La contracción del grafo conserva todos los arcos raster y su longitud (control en `redes/*/control_topologico.json`). Se reabrió cada GeoPackage y se comprobaron tipo, geometrías válidas, cantidad y longitud. Longitud fuera del polígono: cero. Diferencias numéricas raster-vector: trails 1.45519152284e-11 m, paths 2.91038304567e-11 m. Longitud ponderada del evaluador y longitud del grafo se registran separadamente: no deben confundirse en casos de píxeles aislados.

Acuerdo superficial trails/paths (IoU): 37.52 %. Es un acuerdo entre predicciones; no es exactitud ni validación con referencia. No se evaluó GT, reserva E16, precisión, exhaustividad, accesibilidad ni transitabilidad. Los objetos continúan marcados `sin_revision_experta`.

## Tiempos y recursos medidos

| Etapa | Pared s | CPU usuario s | CPU sistema s | Pico RSS MiB |
|---|---|---|---|---|
| inventario | 3.54 | 2.62 | 0.64 | 102.16 |
| recorte | 11.17 | 10.84 | 0.25 | 1963.77 |
| tiles | 8.38 | 8.09 | 0.22 | 2172.20 |
| auditoria_entrada | 5.53 | 5.23 | 0.20 | 2857.69 |
| inferencia | 1300.51 | 5032.22 | 85.13 | 9032.16 |
| mosaico_trails | 5.32 | 5.02 | 0.25 | 2076.55 |
| mosaico_paths | 5.35 | 5.05 | 0.27 | 2232.67 |
| red_trails | 4.79 | 4.63 | 0.11 | 954.44 |
| red_paths | 5.17 | 5.06 | 0.09 | 921.39 |

Procesamiento desde recorte hasta ambas redes (sin inventario ni auditoría): **1340.70 s = 22.35 min**. Suma de etapas hasta redes incluyendo inventario/auditoría: **1349.77 s = 22.50 min**. La tabla termina antes de generar este informe. `estado.json` contiene además tiempo del informe y cierre; `ejecucion_final.json` registra el tiempo de pared total del orquestador, incluidas verificaciones y hashing entre etapas. `tiempos_finales.csv` incluye todas las etapas.

SAM `run.json`: 1299.98 s incluyendo carga, inferencia de ambos prompts, escrituras y láminas. Rendimiento de esa etapa: 0.278 tiles/s; 160.76 km² válidos/h. No sumar superficies solapadas para ese denominador.

Las funciones originales de SAM se instrumentaron sin cambiar cálculos. `perfil_inferencia.csv` registra cada llamada. El primer prompt (`trails`) incluye preprocesamiento y backbone visual; `paths` reutiliza esa visión. No atribuir el costo conjunto a trails solo ni interpretar el prompt adicional como una corrida independiente:

| Bloque medido | N | Total s | Mediana s | p95 s |
|---|---|---|---|---|
| vision_y_prompt | 361 | 1113.26 | 3.078 | 3.199 |
| prompt_adicional | 361 | 156.70 | 0.431 | 0.459 |

CPU usuario+sistema puede superar tiempo de pared por paralelismo. RSS máximo de cada proceso nuevo medido por `/usr/bin/time -l`, bytes nativos de macOS convertidos a MiB (2²⁰ bytes). No sumar picos de etapas secuenciales. Los logs crudos están en `logs/*.recursos.txt`. Equipo: Apple M4 Pro; 51539607552; 12 CPU lógicas; macOS-26.6.2-arm64-arm-64bit. Entorno exacto en `inventario.json`.

Una ejecución secuencial, checkpoint ya en caché local, sin descarga ni entrenamiento. Cache del sistema no purgada; etapa de auditoría lee entradas antes de inferencia. Sin réplicas de rendimiento ni medición de energía/temperatura o carga ajena. p95 describe variación entre tiles de esta corrida, no incertidumbre entre corridas. El comparador tiene costo marginal medible, pero no se hizo un benchmark aislado y repetido trails-versus-paths.

## Utilidad y revisión pendiente

El piloto permite juzgar factibilidad de cómputo, producción de líneas y fragmentación en esta área, con el costo real de preparación, SAM y conversión. Las métricas descriptivas no permiten decidir si detectó suficientes caminos verdaderos. La recomendación D-26 sigue siendo candidata operativa: contrastar estas líneas con una anotación independiente de caminos/senderos visibles, fondo y ambigüedad en subzonas representativas, revisar cortes y falsos enlaces, y justificar tolerancia posicional antes de afirmar utilidad científica. Una corrección posterior requiere otra versión; no se consulta la reserva ni se rellenan trazas con OSM/GNSS.

`mapa_resultados.png` muestra ambas redes con el mismo encuadre. `detalle_resultados.png` muestra ventanas de 504 m centradas en cuantiles Y 25/50/75 % de los píxeles trails, con X mediana local; es inspección sistemática de predicciones, no muestra probabilística de exactitud ni revisión experta.

## Trazabilidad y reproducción

Código y recomendación archivados en `snapshot/`; hashes de entradas originales y checkpoint en `insumos_originales.json` y `checkpoint.json`. Cada etapa en `estado.json` contiene comando, fechas UTC, recursos y hashes de productos. El checkpoint no se duplica; sí se identifica por revisión y hash de archivos disponibles en caché. No se modificaron fuentes de imagen, resultados históricos ni el libro digital.

Desde la raíz del proyecto:

```bash
python/.venv/bin/python python/run_scene_pilot.py --run-dir outputs/OTRA_VERSION
python/.venv/bin/python python/run_scene_pilot.py --run-dir outputs/escena_box_test_20261202_v1 --verify
```

Para reanudar una etapa fallida investigar primero su log y los productos parciales; `--resume` verifica lo completado y no sobreescribe resultados. Los insumos siguen referenciados por rutas absolutas; trasladar el proyecto exige una nueva corrida/configuración. La integridad técnica no certifica validez científica. Esta documentación queda separada y preparada para una incorporación posterior al libro.
