# Sistema de evaluación de caminos con SAM

Versión documental del 26 de noviembre de 2026. Describe el código implementado, sin cambiar parámetros ni recalcular resultados.

La evaluación principal mide recuperación y concordancia de **ejes de caminos**. La comparación raster de superficies se conserva como análisis auxiliar porque sus corredores tienen un ancho supuesto. La referencia combinada OSM+GNSS no es exhaustiva ni equivale a una revisión independiente de terreno.

[Guía visual con los tres diagramas](guia-visual.html).

## 1. Qué pregunta responde cada método

| Método | Pregunta | Referencia | Uso |
|---|---|---|---|
| Lineal con tolerancia | ¿Dónde y cuánto eje conocido recuperamos? | Ejes OSM+GNSS | Comparación principal de parametrizaciones y posprocesos |
| Raster de corredores | ¿Cuánta superficie coincide con un corredor supuesto? | Buffers de 2/4/8 m de ancho total | Sensibilidad al ancho y diagnóstico de máscaras |

Una máscara binaria como salida de SAM no obliga a usar IoU: la métrica se elige por el objetivo y por la evidencia disponible. La evaluación lineal no valida ancho o bordes; los corredores no prueban superficies reales de caminos.

La metodología lineal pertenece a la familia de evaluación de ejes por proximidad, completitud, concordancia y huecos descrita por [Wiedemann, Heipke, Mayer y Jamet](https://www.unibw.de/visual-computing/publikationen-vortraege/publikationen-1/pdf-dateien-publikationen/ieee-1997.pdf). Nuestro código no reproduce todos sus controles: no exige orientación similar ni correspondencia única entre tramos.

## 2. Insumos y formatos

| Insumo | Ruta desde la raíz del proyecto | Función |
|---|---|---|
| GT combinado | `outputs/gt_lineas/gt_lineas.gpkg` | Archivo de referencia cartográfica |
| Copia del GT leída por el evaluador lineal | `outputs/gt_lineas/gt_lineas.shp` y auxiliares | El lector de líneas actual admite Shapefile |
| Zona | `insumos/shapes/zona_eval.shp` | Polígono de recorte |
| Dominio | `outputs/gt_lineas/dominio_zona_eval.tif` | Extensión, CRS y máscara de validez |
| Máscaras SAM | `outputs/sam3_zona_confianza/c020/paths_mosaic.tif`, `c035`, `c050` | Predicciones 0/1 y NoData 255 |
| Configuración lineal | `python/eval_sam_zona_confianza_config.toml` | Referencia, dominio, parámetros y variantes |
| Configuración de continuidad | `python/eval_sam_continuidad_config.toml` | Mismo protocolo y máscaras combinadas |

Los datos se comparan en EPSG:32719, coordenadas métricas. Las máscaras SAM originales tienen píxel de 0,5 m. El GT vigente al generar esta documentación tiene 512 entidades y unos 68,18 km; unos 68,17 km son evaluables con el dominio vigente. Las cifras pertenecen a esta versión de zona y referencia, no son constantes del método.

El proceso `python/build_gt_lines.py` une y recorta fuentes, con prioridad GNSS para solapes exactos, sin desplazar líneas próximas. Por ello pueden persistir ejes cercanos de un mismo camino: es necesario revisar clases, duplicidades y desplazamientos antes de una validación final.

## 3. Flujo lineal paso a paso

[Diagrama del flujo](diagramas/01-flujo-lineal.html).

1. **Construir la grilla común.** `grid()` toma la extensión y CRS del dominio y crea una grilla a la resolución del protocolo. La validez procede de la máscara de la primera banda, remuestreada por vecino más cercano.
2. **Leer el GT como vector.** `load_lines()` verifica CRS y geometría. Cada parte de línea se muestrea a intervalos casi uniformes. Para longitud L y paso s, n = ceil(L/s); las muestras están en los puntos medios de n intervalos iguales y cada una pesa L/n. No es una selección de vértices originales.
3. **Excluir muestras GT fuera del dominio válido.** `inside_grid()` comprueba el píxel donde cae cada muestra. Se registran longitudes totales y excluidas. Es una aproximación por muestreo; no una intersección vectorial exacta con todos los píxeles válidos.
4. **Preparar la predicción raster.** `load_raster()` exige una banda y el mismo CRS. Lleva la predicción a la grilla de vectorización con remuestreo máximo, aplica `dato > umbral` y excluye NoData. Si hay NoData de predicción dentro del dominio válido, el evaluador falla en vez de interpretarlo como ausencia de camino.
5. **Aplicar posprocesamiento configurado.** Cierre morfológico opcional, esqueletización a un píxel y eliminación de componentes aisladas según el mínimo configurado. El filtro aproxima longitud como número de píxeles por resolución; no elimina cada rama corta dentro de un componente grande.
6. **Representar el esqueleto como puntos ponderados.** Se toman centros de píxel y `skeleton_weights()` distribuye longitudes de aristas horizontales, verticales y diagonales entre sus extremos. Se omiten diagonales cuando hay una ruta ortogonal adyacente; un píxel aislado recibe el peso de una resolución. Es longitud aproximada, no área.
7. **Calcular vecinos más cercanos en ambos sentidos.** `nearest()` utiliza un árbol espacial `cKDTree`. De cada muestra GT busca un centro predicho; de cada centro predicho busca una muestra GT. Son distancias euclidianas entre puntos discretos, no distancia exacta entre curvas continuas.
8. **Agregar métricas por ajuste y prueba.** Cada punto contribuye con su peso de longitud. El informe ordena variantes por la métrica declarada en ajuste y luego presenta el diagnóstico de prueba, curvas, estratos, huecos e incertidumbre.

El archivo `eje_predicho.tif` sigue siendo **un raster de esqueleto**, no una línea Shapefile. No se usa el corredor raster de 4 m en esta evaluación. Si la predicción ya es un Shapefile lineal, se muestrea directamente y no pasa por cierre o esqueletización.

## 4. Distancias y tolerancia

[Diagrama de los dos sentidos](diagramas/02-distancias-metricas.html).

Para tolerancia t, una muestra corresponde si su distancia al conjunto opuesto es ≤t. Con t = 10 m, una distancia de 6 m corresponde y una de 14 m no. No se exige ocupar el mismo píxel ni intersectar exactamente una línea sin ancho.

Sean G las muestras GT, P los centros del esqueleto y w sus pesos. Entonces:

- d(g,P): distancia mínima desde una muestra g del GT a los centros predichos.
- d(p,G): distancia mínima desde un centro p predicho a las muestras GT.

El tamaño de píxel de 2 m y el paso GT de 2 m introducen discretización. No interpretar pequeñas diferencias submétricas como mejoras de localización demostradas. La tolerancia de 10 m es operativa; **no es una precisión GPS medida ni el ancho del camino**. Debe calibrarse con una muestra revisada, conservando curvas de sensibilidad. No escoger la tolerancia por el mayor F1.

## 5. Métricas y fórmulas

| Métrica | Fórmula | Interpretación y límite |
|---|---|---|
| Cobertura C | Σ w(g) con d(g,P)≤t / Σ w(g) | Longitud de referencia recuperada; no todos los caminos reales |
| Concordancia A | Σ w(p) con d(p,G)≤t / Σ w(p) | Longitud predicha próxima al GT; no precisión real con referencia incompleta |
| F1 de concordancia | 2CA/(C+A) | Criterio exploratorio para ordenar en ajuste; informar siempre C y A |
| Longitud sin verificar | Σ w(p) con d(p,G)>t | No clasificar automáticamente como falsos positivos |
| Huecos | Secuencias de muestras GT no cubiertas, ≥10 m | Fragmentación dentro de cada entidad; no conectividad topológica global |
| Desplazamiento mediano/P95 | Cuantiles de d(g,P) de las muestras cubiertas | Condicionado a detección; omite caminos no recuperados |

Ejemplo aritmético ilustrativo: si se recuperan 60 de 100 m GT, C = 60 %. Si 40 de 80 m predichos están próximos al GT, A = 50 %. F1 = 54,55 %. Los denominadores son distintos y las longitudes cubiertas en ambos sentidos no tienen por qué coincidir.

La tabla de desplazamientos usa cuantiles de las distancias de muestras, no cuantiles ponderados explícitamente por longitud. Las razones de cobertura y concordancia sí se ponderan por longitud. Las curvas aplican las mismas fórmulas a cada tolerancia.

Si no hay longitud predicha, concordancia no está definida y se muestra vacía; la implementación asigna F1 cero cuando no puede formar una razón positiva. Una predicción vacía no representa una precisión perfecta.

## 6. Parámetros fijos y parámetros que pueden variar

| Grupo | Valores operativos vigentes | Tratamiento |
|---|---|---|
| Referencia y dominio | GT combinado y zona_eval vigentes | Congelar por comparación |
| Resolución del protocolo y paso GT | 2 m / 2 m | Fijos; un cambio crea otro protocolo |
| Tolerancia | Principal 10 m; tabla 5/10/15/20/30 m; curva 0–30 m cada 1 m | Fija; 10 m pendiente de calibración |
| Hueco mínimo | 10 m | Fijo |
| Partición | Bloques 2000 m; fracción objetivo prueba 0,5; semilla 42 | Misma asignación espacial |
| Incertidumbre | Bloques 500 m; 1000 remuestreos; nivel 0,95; semilla 42 | Declarar al comparar |
| Conversión de máscaras base | Resolución 2 m; umbral 0; cierre 1 px; mínimo aislada 20 m | Fija al comparar solo inferencia SAM |
| Inferencia SAM | Prompt, confianza de instancia, umbral de máscara, tiles | Variables del experimento de inferencia |
| Posprocesamiento | Continuidad, cierre, filtro y resolución de vectorización | Variables del experimento de posprocesamiento |

La resolución de vectorización puede cambiar entre variantes manteniendo el paso de referencia del protocolo: el resultado corresponde al sistema completo con esa conversión. Identificarlo como factor del experimento; no atribuirlo a SAM. Un cierre de 1 píxel tiene distinto alcance físico si cambia la resolución.

**Tres umbrales diferentes:** `confidence_threshold` acepta instancias de SAM; `mask_threshold` define los píxeles de sus máscaras; `vectorizacion.umbral` binariza la banda al leerla. En un mosaico ya binario, cambiar el último dentro del intervalo entre 0 y 1 no explora confianza de SAM.

## 7. Ajuste, prueba e incertidumbre

`split()` asigna cada punto mediante índices de bloques métricos de 2 km y un hash estable con semilla 42. La fracción objetivo 0,5 se refiere a asignación de bloques: no garantiza exactamente la mitad de longitud GT o área en prueba. El GT y las predicciones usan la misma regla.

`evaluate()` calcula primero las distancias sobre todos los puntos válidos y luego agrega por partición. Por tanto, permite correspondencias entre puntos a ambos lados de una frontera ajuste/prueba y no aplica una franja de separación. La grilla espacial reduce mezclas locales, pero no garantiza independencia estadística ni ausencia de efectos de borde.

La selección se realiza por F1 de concordancia en ajuste. La prueba se consulta después para interpretar generalización. Esta zona de prueba ya ha orientado discusiones y nuevos experimentos: los resultados siguientes son exploratorios. Para una conclusión confirmatoria se necesita otra zona reservada o un diseño espacial anidado.

Los intervalos de cobertura y concordancia usan bootstrap de bloques de 500 m. Las diferencias pareadas remuestrean los mismos bloques en ambas variantes. Un IC que incluye cero no permite afirmar una diferencia bajo ese procedimiento; excluir cero no implica relevancia práctica ni superioridad global. Los IC no capturan error del GT, ancho supuesto, elección de tolerancia ni selección de área, y no están corregidos por comparaciones múltiples. Puede persistir autocorrelación entre bloques.

El evaluador base produce diferencias pareadas de cobertura y concordancia. Los IC de diferencias de F1 presentes en los experimentos de confianza y continuidad fueron añadidos por sus scripts de resumen: no están disponibles automáticamente para cualquier ejecución.

## 8. Método raster auxiliar

[Diagrama de representaciones](diagramas/03-linea-y-corredor.html).

`python/evaluate_raster_corridors.py` lee directamente el GeoPackage, une sus líneas, crea buffers y rasteriza polígonos por centro de píxel, con `all_touched=False`. Usa píxel nativo 0,5 m alineado con SAM, y la máscara válida de zona_eval. Los solapes de corredores no se cuentan dos veces.

| Parámetro | Valor |
|---|---|
| Ancho total provisional | 4 m |
| Radio del buffer | 2 m a cada lado del eje |
| Sensibilidad | Anchos totales 2 y 8 m; radios 1 y 4 m |
| Píxel | 0,5 m, distinto del ancho |
| Valores | 1 corredor; 0 fuera del corredor dentro del dominio; 255 fuera de dominio |

El fondo 0 no es una anotación de ausencia de caminos comprobada. Se compara con las máscaras originales, sin cierre, esqueletización o filtro. Usa las mismas asignaciones de bloques, pero agrega **área** y no longitud. Sean R el corredor, M la máscara y S su intersección:

- Cobertura de corredor = área(S)/área(R).
- Concordancia de área = área(S)/área(M).
- Dice = 2 área(S)/(área(R)+área(M)).
- IoU = área(S)/área(R∪M).

Los resultados son concordancia contra un ancho supuesto, no precisión de segmentación verificada. No elegir el ancho que maximice Dice. Primero medir anchos y desplazamientos; para métricas de segmentación definitivas, anotar polígonos de caminos y fondo revisado en subzonas, con áreas ambiguas ignoradas. No se calcularon intervalos ni significancia en la primera evaluación raster. No se informa accuracy porque el fondo domina la superficie.

## 9. Resultados existentes y lectura correcta

| Experimento | Carpeta de informe | Evidencia principal |
|---|---|---|
| Confianza SAM | [Evaluación de confianza](../../../outputs/evaluacion_sam_zona_confianza/0edfe6e3fc36/informe.html) | 0,35 gana en ajuste; 0,20 conserva mayor cobertura y F1 en prueba |
| Continuidad | [Paquete documentado](../../../outputs/post-procesos/continuidad-guiada/README.md) | Semillas 0,35 sin límite ganan en ajuste; no demuestran mejora de F1 frente a 0,20 |
| Raster de corredores | [Informe de superficies](../../../outputs/evaluacion-mascaras/corredores-gt/informe.html) | Sensibilidad al ancho; referencia provisional |

No comparar porcentajes de dominios o versiones GT distintos como si fueran mejoras del modelo. Tampoco comparar F1 lineal con Dice de área como si fueran la misma medida. Una mayor concordancia puede corresponder a predecir menos caminos.

## 10. Reproducibilidad y comandos

Ejecutar desde la raíz del proyecto, con el entorno Python existente:

```bash
# Preparar GT y dominio tras modificar zona_eval.
python/.venv/bin/python python/build_gt_lines.py
python/.venv/bin/python python/clip_pleiades.py --source insumos/pleiades/C16_17_box-test.tif --polygon insumos/shapes/zona_eval.shp --output outputs/gt_lineas/dominio_zona_eval.tif --overwrite

# Validar configuración sin calcular métricas.
python/.venv/bin/python python/evaluate_routes.py --config python/eval_sam_zona_confianza_config.toml --dry-run

# Evaluar las máscaras existentes; no ejecuta SAM.
python/.venv/bin/python python/evaluate_routes.py --config python/eval_sam_zona_confianza_config.toml

# Evaluar máscaras de continuidad ya generadas.
python/.venv/bin/python python/evaluate_routes.py --config python/eval_sam_continuidad_config.toml

# Crear corredores y comparar superficies; reemplaza las salidas raster de ese experimento.
python/.venv/bin/python python/evaluate_raster_corridors.py
```

Si la nueva zona supera la cobertura de los tiles inferidos, completar primero las predicciones de los tiles necesarios. No tratar cobertura faltante como ceros. Congelar o copiar insumos antes de regenerar una zona: las rutas canónicas de GT y dominio se reemplazan.

El ID lineal combina referencia, dominio, protocolo, partición, incertidumbre, selección y huellas de datos/código. Cada variante incorpora su máscara, opciones de conversión y procedencia de inferencia cuando existe `run.json`. Cambiar rutas también puede crear otro ID aunque las geometrías sean equivalentes. Variantes idénticas se reutilizan; `--force` obliga a recalcular.

Salidas base: `protocolo.json`, `comparacion.csv/json`, `comparacion_pareada.csv`, `informe.html`, curvas SVG y carpetas por variante con `resumen.json`, `curvas.csv`, `estratos.csv`, `bloques.csv`, y `eje_predicho.tif` si la entrada es raster. Los resúmenes ampliados de experimentos son una etapa adicional; volver a ejecutar el evaluador regenera el HTML base.

Separar siempre tiempos de inferencia, mosaico, generación del posproceso y evaluación. Los segundos de un barrido que reutiliza máscaras no son tiempo de ejecutar SAM.

## 11. Correspondencia con el código

| Función o script | Responsabilidad |
|---|---|
| `build_gt_lines.py` | Unión, recorte, procedencia y copias del GT |
| `evaluate_routes.grid`, `inside_grid` | Grilla y validez del dominio |
| `sample_line`, `load_lines` | Muestras y pesos del GT o predicción vectorial |
| `load_raster`, `skeleton_weights` | Máscara a esqueleto y longitudes aproximadas |
| `nearest`, `scores` | Distancias y razones ponderadas |
| `split`, `evaluate` | Partición y agregación de métricas |
| `confidence`, `paired_comparisons` | IC de métricas y diferencias pareadas |
| `gaps` | Huecos por entidad y partición |
| `evaluate_raster_corridors.py` | Buffers, rasterización y métricas de área |
| `build_sam_continuity.py` | Generación de máscaras conectadas, sin usar GT |

Los archivos ejecutables están en `python/`. Esta guía describe su estado, no introduce una implementación alternativa.

## 12. Condiciones para una validación científica final

1. Revisar clases de camino, duplicados, posiciones y topología del GT; registrar su incertidumbre.
2. Medir y justificar la tolerancia espacial sin optimizarla contra los resultados de SAM.
3. Congelar versión de referencia, zona, protocolo y código antes de comparar variantes.
4. Reservar otra zona para prueba final, sin usarla para escoger parámetros.
5. Revisar detecciones sin GT antes de llamarlas falsos positivos.
6. Para ancho y calidad de máscara, disponer de polígonos revisados; para conectividad navegable, disponer de un grafo de referencia revisado y nodificado.

[SpaceNet](https://www.spacenet.ai/spacenet-roads-dataset/) utiliza APLS para evaluar redes viales. No lo calculamos actualmente porque los huecos por entidad no sustituyen una evaluación de grafos. [Rasterio](https://rasterio.readthedocs.io/en/stable/topics/features.html) y [Shapely](https://shapely.readthedocs.io/en/stable/manual.html#object.buffer) documentan las operaciones usadas en la comparación de corredores.
