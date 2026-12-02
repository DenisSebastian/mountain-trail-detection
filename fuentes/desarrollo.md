# Evaluación y búsqueda de prompts en desarrollo

Esta extensión de PRY-04 prepara una partición espacial dentro de zona_eval y permite comparar predicciones sin calcular métricas de la reserva. El GT de desarrollo sigue siendo OSM+GNSS sin revisión exhaustiva: las comparaciones permiten preselección exploratoria, no estimar precisión real ni declarar una mejora confirmatoria.

## Partición implementada

`optimization_development.py prepare` elige el eje de mayor extensión del polígono y encuentra un corte que reserva 25 % de su área en el extremo de coordenadas mayores. La regla no utiliza resultados de SAM ni clases del GT para escoger sectores.

Los tiles que intersectan la reserva se asignan a ella. Sólo se admiten en desarrollo tiles cuyas huellas no comparten superficie con la unión de huellas de reserva. El dominio de desarrollo se limita a la zona cubierta por esos tiles; la superficie restante es una franja excluida. Las huellas pueden tocarse en el borde, pero no comparten área de píxeles fuente.

En la versión inicial:

| Sector | Área geométrica | Tiles |
|---|---:|---:|
| Desarrollo | 11,854 km² | 84 |
| Reserva propuesta | 4,473 km² | 36 |
| Separación excluida | 1,564 km² | No se evalúa |

Las áreas no equivalen a superficie raster válida ni a la suma de ventanas solapadas. La auditoría sólo cubre el teselado actual de 1008 px; un tamaño, solape u origen distinto exige volver a comprobar las huellas. Falta revisar representación de clases, sombra, vegetación y ancho en los sectores. El historial global ya fue explorado, por lo que esta separación local no produce una prueba externa independiente.

## Paquete de desarrollo

En `outputs/optimizacion/zona_eval_20261126_v1/desarrollo_v1/`:

- `subzonas.gpkg`: polígonos de desarrollo, reserva propuesta y separación, para QGIS.
- `manifest_desarrollo.csv` y `manifest_reserva.csv`: pertenencia de tiles.
- `dominio.tif`: dominio nativo recortado, con NoData fuera de desarrollo.
- `base_mosaic.tif`: reconstrucción de la base usando únicamente los 84 tiles admitidos.
- `referencia.shp` y auxiliares: geometrías recortadas a desarrollo. El atributo `largo_m` conserva el valor de origen; la evaluación calcula longitud desde la geometría recortada.
- `protocolo.json`: tolerancias, conversión e incertidumbre fijas.
- `integridad.json`: hashes de los archivos del paquete.

El evaluador carga exclusivamente la referencia y el dominio del paquete. Primero excluye los píxeles nativos fuera de desarrollo, antes de agregar por máximo a 2 m; filtra los puntos antes de calcular distancias. No llama a la partición histórica ajuste/prueba, no carga el GT global y no calcula métricas de reserva. Verificar hashes de archivos de partición no implica evaluarlos.

Los resultados se publican desde una carpeta `.pending`, contienen código, hashes, curvas y resumen. La salida no se sobrescribe. Los intentos de preparación interrumpidos se conservan con sufijo identificable.

## Comandos

Desde la raíz del proyecto:

```bash
python/.venv/bin/python python/optimization_development.py prepare --campaign outputs/optimizacion/zona_eval_20261126_v1

python/.venv/bin/python python/optimization_development.py evaluate --campaign outputs/optimizacion/zona_eval_20261126_v1 --prediction outputs/optimizacion/zona_eval_20261126_v1/desarrollo_v1/base_mosaic.tif --output outputs/optimizacion/zona_eval_20261126_v1/E02_desarrollo_base_v1

python/.venv/bin/python python/run_optimization_prompts.py --campaign outputs/optimizacion/zona_eval_20261126_v1

python/.venv/bin/python python/validate_optimization_prompts.py --campaign outputs/optimizacion/zona_eval_20261126_v1
```

La segunda orden se ejecuta una vez por salida. La tercera es reanudable y puede requerir varios minutos de inferencia CPU; no usa servicios remotos y exige el checkpoint ya disponible localmente.

## Experimento E03

Se comparan `paths`, `trails`, `footpath` y `dirt road` con tiles idénticos, confianza 0,20, máscara 0,50, unión OR y conversión base. Las características visuales de cada tile se reutilizan entre prompts según el inferidor existente. No se entrenan pesos ni se combinan prompts.

`E03_prompts_v1/estado.json` registra dependencias, comandos, tiempos y estado. Las configuraciones y el manifiesto apuntan a copias de los insumos congelados. El inferidor y mosaico son las versiones archivadas en la campaña. Los nuevos evaluadores y ejecutores también se copian junto a sus resultados.

El informe de comparación usa F1 de concordancia en desarrollo para ordenar variantes y conserva cobertura, concordancia y huecos. El orden sirve para seleccionar candidatos provisionales. No reemplaza los criterios científicos de recuperación, precisión revisada y conexiones correctas del plan.

## Resultados vigentes de E03

Los resultados vigentes están en `E03_prompts_validacion_v2/comparacion.json` y `comparacion.csv`. Se conserva la primera comparación de `E03_prompts_v1` para trazabilidad: presentaba una diferencia de −0,020 pp de concordancia en paths causada por recortar después del remuestreo máximo. La versión 2 aplica recorte nativo común antes de agregar; no repite inferencia ni cambia umbrales. La corrección tiene una prueba específica de exclusión en celdas de borde.

| Prompt | Cobertura | Concordancia | F1 de concordancia |
|---|---:|---:|---:|
| trails | 47,21 % | 89,18 % | 61,74 % |
| paths | 48,32 % | 62,45 % | 54,49 % |
| dirt road | 10,94 % | 58,15 % | 18,42 % |
| footpath | 12,15 % | 33,42 % | 17,82 % |

La inferencia de 84 tiles × 4 prompts registró 391,14 s (6,52 min), sin incluir mosaicos y evaluación posteriores. Las 84 máscaras paths son idénticas píxel a píxel a las congeladas. Con el mismo recorte, sus tres métricas coinciden exactamente con la base de desarrollo. El control está en `E03_prompts_validacion_v2/control_base.json`.

`trails` aumenta F1 exploratorio 7,26 pp y concordancia 26,73 pp, pero reduce cobertura 1,11 pp. Su longitud sin verificar baja de 8,03 a 1,56 km; no se interpreta como reducción demostrada de falsos positivos. No satisface la meta de aumentar recuperación en 3 pp. Por eso se conserva `paths` como base y `trails` como candidato provisional para sensibilidad de máscara. No se declara superioridad estadística ni científica a partir del ranking; no se calculó un IC pareado de estas diferencias.

E04 quedó preparado en `E04_preparacion_v1/`: confianza 0,20 y máscara 0,30/0,50/0,70 con trails; 0,50 se reutiliza de E03 y se prepararon TOML independientes para 0,30 y 0,70. Sus inferencias aún no se ejecutaron.

## Revisión visual preparada

`prepare_development_review.py --campaign outputs/optimizacion/zona_eval_20261126_v1` produce `revision_desarrollo_v1/`, con doce ubicaciones diagnósticas y dos láminas. Cada fila muestra la imagen, la máscara base y la referencia auxiliar. El círculo amarillo señala la ubicación; las ventanas cubren 128 × 128 m. Los campos de revisión de `casos.csv` quedan vacíos: generar una lámina no adjudica verdad ni causa del error. Las imágenes conservan la correspondencia RGB provisional de la preparación inicial.

## Base bajo el nuevo dominio

La primera base tiene 46,592 km de referencia evaluable; cobertura 48,32 %, concordancia 62,45 % y F1 de concordancia 54,49 %. Son cifras de desarrollo con referencia auxiliar. No comparar sus porcentajes como mejora frente al 41,49 % de F1 histórico de prueba: los dominios son diferentes.

## Pendientes científicos

Confirmar RGB, revisar clases y visibilidad y anotar las subzonas antes de una validación final. Ningún resultado de esta extensión da por completada la revisión humana de E01. Las detecciones sin correspondencia siguen sin verificar; las omisiones del GT no necesariamente son caminos visibles en la imagen.

Pruebas: `python/.venv/bin/python -m unittest discover -s python -p 'test_*.py'`. Incluyen conservación del área de la partición, ausencia de solape entre huellas, detección de paquetes alterados y exclusión de predicciones fuera del dominio antes del emparejamiento.
