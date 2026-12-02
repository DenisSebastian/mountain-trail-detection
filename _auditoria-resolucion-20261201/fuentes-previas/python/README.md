# Preparación de imágenes Pléiades para SAM 3

La implementación inicial del [plan de optimización en zona_eval](OPTIMIZACION.md) congela insumos, audita la referencia, reproduce la base y genera capas de discrepancias. Ejecutar `python/.venv/bin/python python/run_optimization.py` desde la raíz; no vuelve a inferir SAM ni sobrescribe experimentos históricos.

La evaluación aislada y E03 se documentan en [desarrollo y prompts](DESARROLLO.md). La ejecución y el análisis de E04 están en [sensibilidad al umbral de máscara](E04_MASCARAS.md).

E05 y su caché de salidas crudas se documentan en [interacción entre confianza y máscara](E05_INTERACCION.md).

E06 compara [resolución de extracción de ejes](E06_RESOLUCION.md), con muestras GT fijas y medición de tiempo y memoria por proceso.

La [documentación del sistema de evaluación](../bitacora/pipelines/evaluacion/README.md) explica las métricas lineales y raster, sus parámetros y límites, con una [guía visual de tres diagramas](../bitacora/pipelines/evaluacion/guia-visual.html).


La guía principal para configurar, ejecutar y revisar SAM 3 está en [README.md](../README.md).

La evaluación posterior al mosaico se configura en [eval_config.toml](eval_config.toml) y se ejecuta con `python/evaluate_routes.py`. El protocolo estadístico y la interpretación de resultados están en [PIPE-02 Evaluación de rutas](../bitacora/pipelines/PIPE-02%20Evaluación%20de%20rutas.md).

## Entorno

Se utilizó Python 3.12. Las dependencias directas están fijadas en `requirements.txt`.

```bash
uv venv --python 3.12 python/.venv
uv pip install --python python/.venv/bin/python -r python/requirements.txt
```

Los comandos se ejecutan desde la raíz del proyecto. También se pueden pasar rutas distintas con `--source`, `--polygon`, `--output` o `--output-dir`; consultar `--help` en cada script.

## 1. Recorte espacial

```bash
python/.venv/bin/python python/clip_pleiades.py
```

Entrada: `insumos/pleiades/C16_17.tif` y `insumos/shapes/box-test.shp` (con sus archivos `.shx`, `.dbf` y `.prj`). Salida: `insumos/pleiades/C16_17_box-test.tif`.

El script transforma el polígono al CRS del raster cuando es necesario, obtiene la ventana mínima que lo contiene y aplica la máscara por centro de píxel. Lee y escribe bloques de 512 × 512 píxeles; conserva las tres bandas de 16 bits, el tamaño de píxel, el CRS y el valor `nodata` del origen. Los píxeles fuera del polígono quedan como `nodata`. El GeoTIFF usa compresión DEFLATE sin pérdida. El archivo final reemplaza al temporal solamente después de completar el proceso.

En estos insumos el recorte mide **20.032 × 16.000 píxeles**, tiene resolución **0,5 m/píxel** y CRS **EPSG:32719**.

## 2. Tiles para inferencia

```bash
python/.venv/bin/python python/tile_pleiades.py
```

Salida: `insumos/pleiades/tiles/`. La configuración inicial produce PNG RGB de **1.008 × 1.008 píxeles** (504 × 504 m) con al menos **128 píxeles de solape**. Las ventanas se distribuyen de forma uniforme entre los extremos del recorte, sin cambiar la resolución espacial. Se omiten las ventanas que no contienen ningún píxel válido. Para estos insumos se generaron **361 tiles**.

La conversión de 16 a 8 bits aplica a cada banda los percentiles 2 y 98 estimados una sola vez mediante una muestra regular del recorte. Esto evita cambios de contraste entre tiles. Los píxeles `nodata` son negros. No se altera el GeoTIFF de 16 bits.

`manifest.csv` conserva para cada PNG la fila, columna, ventana de píxeles, límites espaciales en EPSG:32719 y proporción de píxeles válidos. `metadata.json` registra el raster de origen, tamaño, transformación geográfica, parámetros y límites del contraste. Para volver a ubicar una máscara predicha sobre el recorte, se usa `pixel_x`/`pixel_y` del manifiesto y se descartan los píxeles inválidos y las zonas duplicadas por el solape según el método de fusión que adopte el experimento.

El raster original no declara nombres de banda ni una interpretación RGB formal. Se utiliza el orden **1 → R, 2 → G, 3 → B**; una tesela central se inspeccionó visualmente, pero esta correspondencia debe confirmarse con los metadatos del proveedor antes de analizar resultados científicamente. SAM 3 es un modelo de **segmentación guiada por indicaciones**, no un clasificador cerrado de clases. Estos scripts preparan sus imágenes de entrada; no realizan inferencia ni asignan etiquetas.

La resolución de 1.008 × 1.008 procede del [procesador oficial de SAM 3](https://github.com/facebookresearch/sam3/blob/main/sam3/model/sam3_image_processor.py). El solape de 128 píxeles y el contraste por percentiles son decisiones de este proyecto, que deben reportarse junto con la evaluación.

Para regenerar salidas existentes de forma explícita, agregar `--overwrite` a cada comando.

## 3. Prueba de SAM 3 con texto

La inferencia utiliza la implementación de [SAM 3 en Transformers](https://huggingface.co/docs/transformers/model_doc/sam3). El archivo `sam3_config.toml` reúne rutas, selección y cantidad máxima de tiles, proporción mínima de píxeles válidos, identificador y revisión del modelo, dispositivo, precisión, hilos, prompts, umbrales y estilo de superposición. Por defecto compara `paths`, `dirt paths` y `trails` en tres tiles. Para probar otro concepto, editar la lista `prompts` y los tiles seleccionados.

```bash
uv pip install --python python/.venv/bin/python -r python/requirements-sam3.txt
python/.venv/bin/python python/run_sam3.py --dry-run
python/.venv/bin/python python/run_sam3.py
```

El modelo `facebook/sam3` [requiere aceptar sus condiciones en Hugging Face](https://huggingface.co/facebook/sam3). La configuración inicial usa `local_files_only = true` porque el checkpoint ya estaba en caché en el equipo de esta prueba. En otro equipo se necesita acceso aprobado y autenticación (`hf auth login`); después se puede cambiar `local_files_only` a `false`. No se guarda ningún token en la configuración.

La prueba guarda resultados en `outputs/sam3_paths_trial/`:

- `review.png`: comparación de cada tile original con las tres superposiciones.
- `*_overlay.png`: máscara coloreada sobre la imagen para inspección visual.
- `*_mask.tif`: máscara GeoTIFF en EPSG:32719; **1** = detección, **0** = válido sin detección, **255** = `nodata`.
- `detections.csv`: instancia, prompt, puntaje, área y caja en píxeles y coordenadas del mapa.
- `run.json`: configuración efectiva, versión del modelo, dispositivo, duración y resumen por tile/prompt.

El modelo procesa una imagen una vez y reutiliza sus características visuales para todos los prompts. No usa etiquetas ni ajusta pesos: es una **inferencia de segmentación de vocabulario abierto**, a veces denominada *zero-shot*. El umbral de confianza **0,2** sirve solo para revisar propuestas. En el tile central, `paths` produjo 26 instancias con puntajes entre 0,204 y 0,441; con umbral 0,5 no produjo ninguna. La inspección visual muestra trazas plausibles en ese tile, pero también omisiones y una propuesta dudosa en otro. No hay todavía una medida de precisión ni de exhaustividad: se necesitan anotaciones de referencia y revisión de terreno para evaluarlas. Las máscaras se conservan por tile y prompt; esta prueba no fusiona las áreas solapadas.

La [referencia de Wherobots](https://wherobots.com/blog/sam3-earth-observation-rasterflow/) muestra SAM 3 aplicado a imágenes aéreas con prompts y tiles de 1.008 píxeles; [geosam](https://walker-data.com/geosam/) ofrece una interfaz geoespacial en R. Este pipeline mantiene las entradas y salidas georreferenciadas localmente en Python para una prueba controlada y reproducible.

## Referencia lineal combinada OSM + GNSS

La cobertura `outputs/gt_lineas/gt_lineas.gpkg` (capa `gt_lineas`) une todas las líneas de `insumos/shapes/osm_red_vial.gpkg` y `outputs/gt_gnss/gnss_ejes.shp`, recortadas al polígono `insumos/shapes/zona_eval.shp`. Se guarda en EPSG:32719, con copia Shapefile para el evaluador actual. `fuente` e `id_origen` conservan la procedencia; se mantienen los atributos de uso y atletas de GNSS, con `sin_dato` y cero para OSM. `resumen.json` registra longitudes, método y hashes de los insumos.

Se eliminan solapes geométricos exactos con prioridad GNSS, sin desplazar líneas cercanas ni aplicar filtros de clases OSM. Esta referencia combinada permite reutilizar el recorte; no constituye una anotación exhaustiva e independiente de terreno. La evaluación conserva su dominio raster y muestrea únicamente los tramos dentro de ese dominio. Las métricas con este GT pertenecen a un protocolo distinto del GNSS anterior.

```bash
uv pip install --python python/.venv/bin/python -r python/requirements-gt.txt
python/.venv/bin/python python/build_gt_lines.py
python/.venv/bin/python python/evaluate_routes.py --config python/eval_gt_lineas_config.toml --dry-run
python/.venv/bin/python python/evaluate_routes.py --config python/eval_gt_lineas_config.toml
```

### Barrido rápido dentro de zona_eval

El experimento `python/eval_gt_lineas_barrido_config.toml` compara nueve combinaciones de `cierre_px` (0, 1, 2) y `min_aislada_m` (0, 20, 50) sobre las máscaras existentes de tiles 1008 px. La primera entrada es la base estándar recalculada dentro de la zona. Se selecciona por F1 en ajuste; prueba se utiliza para diagnóstico final.

```bash
python/.venv/bin/python python/clip_pleiades.py --source insumos/pleiades/C16_17_box-test.tif --polygon insumos/shapes/zona_eval.shp --output outputs/gt_lineas/dominio_zona_eval.tif
python/.venv/bin/python python/evaluate_routes.py --config python/eval_gt_lineas_barrido_config.toml
```

La salida se identifica por el protocolo. Copiar la configuración ejecutada a `configuracion.toml` dentro de esa carpeta y ejecutar `python/.venv/bin/python python/summarize_gt_sweep.py outputs/evaluacion_gt_lineas_barrido/ID_PROTOCOLO` añade la tabla de parámetros, el ranking y la interpretación al informe. El primer barrido quedó en [informe 97b52c51715e](../outputs/evaluacion_gt_lineas_barrido/97b52c51715e/informe.html): cierre 2 / mínimo 50 gana en ajuste, pero pierde cobertura y F1 en prueba frente a la base.

La auditoría `python/.venv/bin/python python/audit_gt_experiment.py` verifica equivalencia GeoPackage/Shapefile, añade un IC pareado de la diferencia de F1 y una guía de presentación al informe 97b52c51715e. Requiere `tiempos_evaluacion.json` (tres recálculos forzados del barrido), junto con los resultados y la procedencia de inferencia existentes. Ejecutar después de `summarize_gt_sweep.py`, pues el evaluador regenera el HTML al volver a ejecutarse. Las mediciones del 25-11-2026 fueron 9,42, 9,46 y 9,54 segundos para las nueve variantes completas; no incluyen inferencia SAM ni creación del dominio.

Tras modificar zona_eval se regeneraron el GT y el dominio y se repitieron las nueve variantes. Informe vigente: [0edfe6e3fc36](../outputs/evaluacion_gt_lineas_barrido/0edfe6e3fc36/informe.html), GT de 512 tramos / 68,184 km. Los insumos, configuración y scripts están copiados dentro de la carpeta de resultados; los resultados previos se conservan. La auditoría ahora recibe la carpeta: `python/.venv/bin/python python/audit_gt_experiment.py outputs/evaluacion_gt_lineas_barrido/0edfe6e3fc36`.

### Confianza de inferencia SAM dentro de zona_eval

Se ejecutaron tres corridas independientes en CPU de 130 tiles originales de 1008 px, manteniendo prompt `paths`, máscara 0,5 y posprocesamiento 1 px / 20 m; solo cambió `confidence_threshold` (0,2 / 0,35 / 0,5). Este umbral se aplica en el posprocesador de instancias de SAM después del forward; no modifica sus pesos ni el cierre geométrico del evaluador.

Los manifiestos, configuraciones y logs están en `outputs/sam3_zona_confianza`. Preparación: `python/prepare_sam_zone_confidence.py`; ejecución: `python/run_sam_zone_confidence.py`; evaluación: `python/evaluate_routes.py --config python/eval_sam_zona_confianza_config.toml`; tabla e interpretación: `python/summarize_sam_zone_confidence.py outputs/evaluacion_sam_zona_confianza/0edfe6e3fc36`. Los scripts de inferencia no sobrescriben corridas existentes por defecto.

[Informe de confianza y tiempos](../outputs/evaluacion_sam_zona_confianza/0edfe6e3fc36/informe.html) y [tabla CSV](../outputs/evaluacion_sam_zona_confianza/0edfe6e3fc36/resultados_tiempos.csv). Se seleccionó 0,35 por F1 en ajuste (68,08 %), pero en prueba su F1 fue 34,16 %, frente a 41,49 % de la base 0,2. El cambio de F1 fue −7,32 pp, IC espacial pareado 95 % [−15,30; −0,61] pp: no hay mejora de generalización en esta comparación exploratoria. Los procesos de inferencia tardaron 7,15 / 7,33 / 7,30 min, respectivamente, una medición por configuración. La evaluación conjunta tardó 4,69 s.

Auditoría de solape: `python/.venv/bin/python python/check_sam_overlap.py` verifica los 130 tiles, grillas y anidamiento de máscaras y genera `outputs/sam3_zona_confianza/comparacion_confianza_zona.tif` con estilo QML: magenta solo 0,20; naranja común 0,20/0,35; verde común a las tres. Resultado: ningún píxel de un umbral mayor fuera del umbral menor.

### Combinación por continuidad

`python/.venv/bin/python python/build_sam_continuity.py` genera ocho máscaras a 2 m usando 0,20 como soporte y semillas 0,35 o 0,50; distancia geodésica de 8 vecinos limitada a 20, 50 o 100 m, o conectividad sin límite. No usa el GT para generar máscaras ni ejecuta SAM. No controla ancho y puede conservar manchas conectadas.

Evaluación: `python/.venv/bin/python python/evaluate_routes.py --config python/eval_sam_continuidad_config.toml`. Informe ampliado: `python/.venv/bin/python python/summarize_sam_continuity.py outputs/evaluacion_sam_continuidad/0edfe6e3fc36` (requiere tiempo_evaluacion.json con el tiempo del recálculo medido). [Informe de continuidad](../outputs/evaluacion_sam_continuidad/0edfe6e3fc36/informe.html). Las tres referencias originales se reproducen exactamente; seleccionada por ajuste: semillas 0,35 sin límite (F1 ajuste 71,99 %). F1 prueba 39,84 % frente a 41,49 % de 0,20; Δ −1,65 pp, IC 95 % [−5,04; +1,20] pp, sin mejora concluyente. Las ocho máscaras se generaron en 3,61 s y la evaluación forzada de once variantes tomó 6,97 s, una medición de cada etapa.

Los resultados y la documentación de continuidad se encuentran organizados en [outputs/post-procesos/continuidad-guiada](../outputs/post-procesos/continuidad-guiada/README.md), con copias de insumos, máscaras, código y configuración de reevaluación.

Evaluación de máscaras por superficie: `python/.venv/bin/python python/evaluate_raster_corridors.py` genera corredores GT de ancho supuesto 2/4/8 m con píxel 0,5 m, guarda copias en `outputs/gt_lineas/raster` y compara las tres confianzas en [corredores-gt](../outputs/evaluacion-mascaras/corredores-gt/informe.html). Es un protocolo de concordancia con corredores, no un GT exhaustivo de polígonos. El ancho 4 m es provisional y no se selecciona por maximizar métricas.
