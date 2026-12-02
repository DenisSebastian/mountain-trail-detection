# Detección de rutas de montaña con SAM 3

Este proyecto prueba si [SAM 3](https://huggingface.co/docs/transformers/model_doc/sam3) puede localizar caminos visibles en imágenes satelitales Pléiades usando frases como `paths`. El modelo devuelve **máscaras de segmentación**, cajas y puntajes por instancia. La prueba usa un modelo preentrenado, sin etiquetas ni ajuste de pesos (*zero-shot*). El pipeline incluye una evaluación exploratoria contra ejes GNSS; todavía no mide precisión frente a una referencia exhaustiva e independiente de terreno.
La [guía técnica del sistema de evaluación](bitacora/pipelines/evaluacion/README.md) y su [versión visual con tres diagramas](bitacora/pipelines/evaluacion/guia-visual.html) explican cómo se comparan máscaras y ejes, las fórmulas, los parámetros y las limitaciones del GT.


## Flujo de trabajo

```text
C16_17.tif + box-test.shp
          ↓ recorte espacial
C16_17_box-test.tif (16 bits, 0,5 m/píxel)
          ↓ tiles y contraste RGB común
361 PNG de 1008 × 1008 + manifest.csv
          ↓ SAM 3 + prompts de texto
máscaras GeoTIFF + superposiciones PNG + puntajes + lámina de revisión
          ↓ mosaico y evaluación contra ejes GNSS
tablas CSV/JSON + informe HTML + curvas SVG
```

El recorte y los tiles ya están generados. La prueba inicial procesa solo **tres tiles** para revisar resultados antes de ampliar la cobertura. Los scripts de preparación y sus decisiones técnicas se explican en [python/README.md](python/README.md).

## Ejecución rápida

Ejecuta los comandos desde la **raíz del proyecto**. Se requiere Python 3.12 y `uv`. Si ya existe `python/.venv`, omite la primera línea.

```bash
uv venv --python 3.12 python/.venv
uv pip install --python python/.venv/bin/python -r python/requirements-sam3.txt
python/.venv/bin/python python/run_sam3.py --dry-run
python/.venv/bin/python python/run_sam3.py --overwrite
```

`--dry-run` comprueba la configuración y muestra qué tiles y prompts se procesarán **sin cargar el modelo**. `--overwrite` reemplaza la carpeta de resultados anterior solo cuando la nueva corrida terminó correctamente. Si es la primera ejecución y la carpeta de salida no existe, puedes omitirlo.

La configuración actual usa `local_files_only = true` porque el checkpoint de SAM 3 ya está en la caché de este equipo. En otro equipo, primero solicita y acepta el acceso a [`facebook/sam3`](https://huggingface.co/facebook/sam3), inicia sesión con `python/.venv/bin/hf auth login` y cambia `local_files_only = false` en la configuración. El modelo no se descarga ni se entrena en cada corrida.

## Procesar todos los tiles

La configuración [python/sam3_full_config.toml](python/sam3_full_config.toml) selecciona los **361 tiles** del manifiesto, incluso los que contienen muy poca superficie válida, y usa solo el prompt `paths`. Guarda una corrida independiente en `outputs/sam3_paths_full/`.

```bash
python/.venv/bin/python python/run_sam3.py --config python/sam3_full_config.toml --dry-run
python/.venv/bin/python python/run_sam3.py --config python/sam3_full_config.toml
python/.venv/bin/python python/merge_sam3_masks.py
```

Si ya existen las salidas y quieres regenerarlas, agrega `--overwrite` al comando correspondiente. `merge_sam3_masks.py` crea `paths_mosaic.tif`, un mapa único en EPSG:32719: conserva un píxel si **cualquier** tile solapado lo detectó. Las instancias duplicadas entre tiles no se cuentan como objetos únicos en `detections.csv`. La revisión visual se reparte en `review.png`, `review_002.png`, etc., con hasta 12 tiles por lámina.

La corrida completa de esta imagen terminó en unos **20 minutos** en CPU. Generó [361 máscaras](outputs/sam3_paths_full/), [31 láminas de revisión](outputs/sam3_paths_full/review.png) y el [mosaico `paths_mosaic.tif`](outputs/sam3_paths_full/paths_mosaic.tif). Hubo detecciones en **135 tiles** y **1.646 instancias sumadas entre tiles** en [`detections.csv`](outputs/sam3_paths_full/detections.csv). Son propuestas sin validación de terreno ni eliminación de duplicados; el mosaico marca el **2,57 %** de los píxeles válidos del recorte.

## Evaluar y comparar modelos

La configuración [python/eval_config.toml](python/eval_config.toml) contiene la referencia `outputs/gt_gnss/gnss_ejes.shp`, el dominio, tolerancias, partición espacial y la lista de predicciones. El evaluador acepta máscaras GeoTIFF o ejes `LineString` Shapefile. Agrega otra entrada `[[predicciones]]` para comparar un nuevo modelo; usa `barrido` para probar combinaciones de umbral y limpieza del eje sin volver a inferir SAM 3.

```bash
uv pip install --python python/.venv/bin/python -r python/requirements-gt.txt
python/.venv/bin/python python/evaluate_routes.py --dry-run
python/.venv/bin/python python/evaluate_routes.py
```

El [informe de evaluación](outputs/evaluacion/101bc12e53fa/informe.html) incluye tablas y curvas SVG. Cada ejecución crea una subcarpeta identificada por el protocolo; dentro están `informe.html`, `comparacion.csv`, `comparacion.json` y los detalles de cada variante. El método y las fórmulas se explican en [PIPE-02 Evaluación de rutas](bitacora/pipelines/PIPE-02%20Evaluación%20de%20rutas.md).

La referencia GNSS es «plata» y puede omitir caminos reales. Por eso **cobertura GNSS** es la medida principal; la longitud predicha lejos del GNSS queda **sin verificar** y no se denomina falso positivo. La precisión, el F1 de clasificación y la topología de la red real requieren una muestra revisada por expertos e independiente del GNSS usado por el modelo.

### Sensibilidad al tamaño de tile

Se compararon tiles de **1008 px** (504 m, 361 tiles válidos) y **756 px** (378 m, 670 tiles válidos), con el mismo modelo, prompt, umbrales y protocolo GNSS. En prueba a 10 m, la cobertura pasó de **26,1 % a 27,8 %**, pero la concordancia bajó de **29,9 % a 28,9 %**. Los IC pareados de ambas diferencias incluyen cero; 756 px tardó **51,4 min** frente a **20,0 min** en CPU. El [informe conjunto](outputs/evaluacion/101bc12e53fa/informe.html) y la [nota del experimento](bitacora/actividades/ACT-2026-11-17%20Comparación%20de%20tamaño%20de%20tiles.md) detallan el método y los límites. Para repetirlo, usar [sam3_tiles_756_config.toml](python/sam3_tiles_756_config.toml) y [eval_tiles_756_config.toml](python/eval_tiles_756_config.toml).

## Cambiar lo que busca el modelo

Edita [python/sam3_config.toml](python/sam3_config.toml). Para probar solo el término inicial:

```toml
[prediction]
prompts = ["paths"]
confidence_threshold = 0.2
mask_threshold = 0.5
```

Puedes reemplazarlo por otras frases, por ejemplo `"dirt paths"` o `"trails"`, o incluir varias para compararlas. Cada frase produce una máscara independiente. Se recomiendan frases breves en inglés, como en los ejemplos de [SAM 3](https://huggingface.co/docs/transformers/model_doc/sam3) y del [experimento geoespacial de Wherobots](https://wherobots.com/blog/sam3-earth-observation-rasterflow/).

### Prueba de edificaciones

La configuración [python/sam3_buildings_config.toml](python/sam3_buildings_config.toml) usa los PNG ya preparados y el mismo modelo con los prompts `buildings`, `rooftops` y `houses`. Selecciona tres tiles con techos visibles y uno sin edificaciones claras, y guarda una salida independiente:

```bash
python/.venv/bin/python python/run_sam3.py --config python/sam3_buildings_config.toml --dry-run
python/.venv/bin/python python/run_sam3.py --config python/sam3_buildings_config.toml
```

En esta prueba de cuatro tiles, [review.png](outputs/sam3_buildings_trial/review.png) muestra detecciones sobre techos con los tres prompts y ninguna en el tile de control. `buildings` cubrió áreas excesivas en el sector residencial denso; `rooftops` produjo máscaras más acotadas, pero omitió varios techos. Son observaciones visuales preliminares, no una medición de exactitud.

La corrida completa usa [python/sam3_buildings_full_config.toml](python/sam3_buildings_full_config.toml), procesa los 361 tiles y guarda sus resultados en [outputs/sam3_buildings_full/](outputs/sam3_buildings_full/). Para reproducirla:

```bash
python/.venv/bin/python python/run_sam3.py --config python/sam3_buildings_full_config.toml
python/.venv/bin/python python/merge_sam3_masks.py --run-dir outputs/sam3_buildings_full --prompt buildings
python/.venv/bin/python python/merge_sam3_masks.py --run-dir outputs/sam3_buildings_full --prompt rooftops
python/.venv/bin/python python/merge_sam3_masks.py --run-dir outputs/sam3_buildings_full --prompt houses
```

Se generaron 1.083 máscaras por tile y 31 láminas de revisión. Los mosaicos [buildings_mosaic.tif](outputs/sam3_buildings_full/buildings_mosaic.tif), [rooftops_mosaic.tif](outputs/sam3_buildings_full/rooftops_mosaic.tif) y [houses_mosaic.tif](outputs/sam3_buildings_full/houses_mosaic.tif) están en EPSG:32719, a 0,5 m/píxel. Entre los píxeles válidos, marcan 3,10 %, 0,82 % y 2,22 %, respectivamente. Son coberturas de propuestas, no superficies edificadas verificadas: en las láminas hay detecciones sobre terreno desnudo con `buildings` y `houses`, y omisiones de techos con `rooftops`. La evaluación con ejes GNSS corresponde solo a senderos y no mide edificaciones.

| Sección | Parámetro | Función |
| --- | --- | --- |
| `inputs` | `manifest`, `tiles_dir` | Ubicación del inventario espacial y de los PNG. |
| `inputs` | `tiles` | Nombres de los tiles a procesar, en ese orden. Con `[]` se toman del manifiesto. |
| `inputs` | `max_tiles` | Límite de tiles para mantener la prueba rápida. |
| `inputs` | `min_valid_fraction` | Omite tiles con demasiados píxeles fuera del área válida. |
| `model` | `id`, `revision` | Modelo y versión fija del checkpoint. |
| `model` | `local_files_only` | Usa únicamente pesos ya descargados si vale `true`. |
| `model` | `device`, `dtype`, `cpu_threads` | Equipo de cómputo, precisión numérica e hilos de CPU. La prueba se verificó con `cpu` y `float32`. |
| `prediction` | `prompts` | Conceptos buscados en cada tile. |
| `prediction` | `confidence_threshold` | Puntaje mínimo para conservar una instancia. |
| `prediction` | `mask_threshold` | Umbral para convertir la máscara probabilística de una instancia en píxeles detectados. |
| `outputs` | `directory`, `overlay_alpha`, `overlay_rgb` | Carpeta de resultados y apariencia de la superposición. |

El umbral de confianza **0,2** es exploratorio: permite ver propuestas que desaparecerían con 0,5 en el tile central. Un puntaje mayor no equivale por sí solo a una ruta real. Para comparar umbrales, cambia el valor, elige otra `directory` de salida y repite la corrida.

## Qué hace `run_sam3.py`

1. Lee el manifiesto y selecciona los tiles con suficiente área válida.
2. Carga el checkpoint de SAM 3 una sola vez. Para cada tile calcula sus características visuales una vez y las reutiliza con cada prompt de texto.
3. Conserva las instancias que superan `confidence_threshold`, aplica `mask_threshold` y excluye los píxeles `nodata`.
4. Usa la posición del tile y el GeoTIFF recortado para escribir una máscara georreferenciada por combinación de tile y prompt.
5. Guarda una imagen superpuesta, una tabla de instancias, un registro de parámetros y una lámina para revisión visual.

SAM 3 identifica **elementos que se parecen al concepto pedido**. No determina por sí solo si una traza es transitable, pública o un acceso efectivo a la montaña.

## Leer los resultados

La corrida de ejemplo está en [outputs/sam3_paths_trial/](outputs/sam3_paths_trial/):

| Archivo | Uso |
| --- | --- |
| [`review.png`](outputs/sam3_paths_trial/review.png) | Comparación de cada tile original con las predicciones de los tres prompts. Es el primer archivo que conviene abrir. |
| `*_overlay.png` | Predicción coloreada sobre un tile a resolución completa. |
| `*_mask.tif` | Máscara en EPSG:32719: `1` detectado, `0` válido sin detección, `255` sin datos. Puede abrirse en QGIS. |
| [`detections.csv`](outputs/sam3_paths_trial/detections.csv) | Una fila por instancia, con prompt, puntaje, área y caja en píxeles y coordenadas proyectadas. |
| [`run.json`](outputs/sam3_paths_trial/run.json) | Parámetros efectivos, versión del modelo, dispositivo, duración y conteos. |

En los nombres `..._p00_...`, `p00` corresponde al primer prompt de la lista; `p01`, al segundo, y así sucesivamente. `run.json` conserva la asociación entre nombre y prompt.

En la prueba inicial (3 tiles × 3 prompts, unos 14 segundos en CPU), `paths` produjo **26 instancias** en el tile `tile_r009_c011.png`, donde varias máscaras siguen trazas visibles. El tile `tile_r006_c009.png` no produjo detecciones; `dirt paths` produjo una propuesta dudosa en `tile_r012_c013.png`. Estos casos muestran por qué hay que inspeccionar la [lámina de revisión](outputs/sam3_paths_trial/review.png) antes de interpretar los conteos como caminos reales.

## Límites de esta prueba

- Las máscaras se guardan **por tile**. La corrida completa también puede producir una máscara unida (`paths_mosaic.tif`), pero no elimina duplicados entre instancias de tiles solapados.
- El eje GNSS permite medir cobertura y concordancia exploratorias, pero no precisión ni desempeño final frente a una referencia de terreno independiente.
- El orden de bandas del raster se asumió como 1→R, 2→G, 3→B para generar los PNG. Debe confirmarse con los metadatos del proveedor antes de un análisis para publicación.
- Para procesar más tiles, aumenta `max_tiles` o cambia `tiles`; revisa primero los resultados y el umbral de esta muestra pequeña.

La preparación de imágenes está documentada en [python/README.md](python/README.md). El enfoque de imágenes geoespaciales con prompts también aparece en [Wherobots](https://wherobots.com/blog/sam3-earth-observation-rasterflow/) y en la biblioteca R [geosam](https://walker-data.com/geosam/); esta implementación usa Python y conserva máscaras GeoTIFF locales para facilitar su inspección.
