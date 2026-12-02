---
tipo: proyecto
id: PRY-04
estado: en-implementacion
version: 1.0
creado: 2026-11-26
actualizado: 2026-12-02
tags: [proyecto, sam3, optimizacion, experimentos, trazabilidad]
---

# Plan de optimización SAM3 en zona_eval

↑ [[00 Maestro - Acceso Montaña]] · [[PRY-01 Contexto y objetivos]] · [[PIPE-02 Evaluación de rutas]]

El objetivo es mejorar la recuperación de senderos y caminos visibles, su localización y continuidad, manteniendo controlado el costo computacional. El producto será una red de ejes `LineString` en EPSG:32719, acompañada de máscaras, evidencia de evaluación y procedencia de cada variante. La optimización se limita a la zona de estudio existente; no se amplía el territorio.

Este documento fija la secuencia de trabajo y las reglas de decisión. El avance y los pendientes vigentes se registran en experimentos.csv; las notas fechadas conservan las decisiones intermedias. Los niveles y umbrales de aceptación siguientes son decisiones operativas propuestas para esta campaña, no óptimos conocidos ni resultados obtenidos.

**Avance del 26-11-2026:** E00 completado; auditoría automática de E01 y reproducción histórica de E02 ejecutadas. Se generó un catálogo espacial automático y 80 ubicaciones para revisión. E01 y E02 permanecen parciales hasta revisar referencia, particiones y causas. El ejecutor inicial y sus resultados se describen en [implementación de la campaña](../../python/OPTIMIZACION.md).

**Continuación técnica:** se implementaron la propuesta de partición espacial y el modo de desarrollo, con 84 tiles admitidos y 36 de reserva propuesta, sin solape de superficie entre sus huellas. Se reprodujo la base en ese dominio y se prepararon doce casos visuales. E03 quedó evaluado exploratoriamente con GT auxiliar conforme a D-18: trails obtuvo mayor F1 de concordancia, pero menor cobertura que paths, por lo que no se promueve como mejora científica. Se conservan ambos candidatos. E04 se cerró el 27-11-2026 manteniendo máscara 0,50; E05 se cerró manteniendo 0,20/0,50; E06 se cerró manteniendo 2 m; El estado vigente de E07–E17 se detalla en el cierre del 01-12-2026. Las anotaciones y la validación científica de E01 siguen pendientes. Detalles en [desarrollo y prompts](../../python/DESARROLLO.md).

## 1. Alcance y resultado esperado

**Cierre automático del 01-12-2026:** E07, E12 y E13 se ejecutaron; se conservaron limpieza histórica, OR y red sin reconexión. E14 exportó redes y E15 cerró candidatos con ablaciones explícitas. E17 entrega producto de desarrollo reproducido desde copias. E08 requiere procedencia; E09–E11 no se activaron por sus criterios documentados. E16 está implementado y preparado, sin evaluación por falta de anotación/acta. E01/E02 mantienen revisión experta. El plan no se declara científicamente validado. Índice, informes y registros vigentes en [documentación de optimización](optimizacion/README.md).

**Síntesis para transferencia del 02-12-2026:** se congela como candidato de piloto `trails`, confianza 0,20, máscara 0,50, ejes 2 m, cierre 1/min20, fusión OR y sin reconexión; `paths` queda como comparador. Es la mejor selección compuesta bajo los resultados y regla operativa actuales, no un óptimo global ni una validación independiente. Ventajas, compromisos y requisitos para aplicar a la escena general están en [SINT-01](optimizacion/SINT-01%20Configuración%20seleccionada%20y%20transferencia%20a%20escena%20general.md), con decisión D-26.

**Cierre E06, 27-11-2026:** paths y trails se evaluaron a 0,5/1/2 m sin cierre ni filtro, manteniendo idénticas muestras GT y la reserva excluida. Se conserva 2 m para E07: las resoluciones finas no aportan mejora práctica y usan más tiempo/memoria. No se promueve eliminar limpieza con esta decisión; los controles históricos se conservan aparte. Ver [E06](../../python/E06_RESOLUCION.md). El estado vigente de E07–E17 se detalla en el cierre del 01-12-2026.

**Cierre E05, 27-11-2026:** se evaluaron los nueve pares confianza × máscara con trails y se reutilizaron los tres controles de E04. El caché reproduce 252 máscaras previas exactamente. Se conserva confianza 0,20 y máscara 0,50: ninguna alternativa cumple el margen práctico y la base tiene el mayor F1 observado. Se calcularon efectos pareados e interacción, sin evaluar reserva. Detalles en [E05](../../python/E05_INTERACCION.md). E06 se cerró manteniendo 2 m y el siguiente experimento es E07, limpieza; E01 mantiene revisión experta pendiente.

**Cierre E04, 27-11-2026:** se ejecutaron máscara 0,30 y 0,70 y se reutilizó 0,50, siempre con trails y confianza 0,20 en desarrollo. Se mantiene 0,50: los otros umbrales no cumplen la mejora práctica de recuperación con concordancia conservada. El bootstrap pareado no muestra mejora de F1 con 0,70. Ver [resultados E04](../../python/E04_MASCARAS.md). E05 se cerró manteniendo 0,20/0,50; E06 se cerró manteniendo 2 m; El estado vigente de E07–E17 se detalla en el cierre del 01-12-2026; E01 conserva sus pendientes de revisión experta.

La pregunta es qué cambios de entrada, inferencia y reconstrucción permiten recuperar más trazados correctos que la configuración base, sin introducir conexiones falsas ni un aumento desproporcionado del costo.

Se incluyen senderos peatonales, huellas y caminos no pavimentados visibles. Las vías pavimentadas se reportarán separadamente como contexto y posible clase confundible. Antes de evaluar, se revisará si las clases de la referencia permiten esta distinción. Las trazas ocultas o temporalmente incompatibles se conservarán en una categoría de incertidumbre; no se eliminarán por coincidir mal con SAM.

La campaña principal usa únicamente imagen para producir predicciones. OSM y GNSS se usan como referencia auxiliar. Cualquier experimento que los incorpore como entrada constituirá otra rama y requerirá evaluación independiente de esas fuentes.

La red resultante representa evidencia cartográfica de trazas visibles. La condición de acceso público, autorización y transitabilidad exige otra evaluación.

## 2. Insumos y configuración de referencia

Rutas relativas a la raíz del proyecto:

| Elemento | Ruta o valor que se congela | Control |
|---|---|---|
| Zona | `insumos/shapes/zona_eval.shp` y auxiliares | Hash de todos los componentes; geometría válida y CRS |
| Raster | `insumos/pleiades/C16_17_box-test.tif` | Hash, máscara válida, transformación y resolución |
| Tiles | `insumos/pleiades/tiles/` | PNG y manifiesto; 1008 px, contraste global p2–p98 |
| Selección inicial | `outputs/sam3_zona_confianza/manifest.csv` | 130 tiles en el registro actual; verificar contra el polígono congelado |
| GT auxiliar | `outputs/gt_lineas/gt_lineas.gpkg`, capa `gt_lineas` | 512 tramos y 68,184 km según resumen actual |
| GT para evaluador actual | `outputs/gt_lineas/gt_lineas.shp` y auxiliares | Comprobar equivalencia geométrica y de atributos con GPKG |
| Dominio de evaluación | `outputs/gt_lineas/dominio_zona_eval.tif` | Validez dentro de zona_eval y alineación con raster |
| SAM | `facebook/sam3`, revisión `3c879f39826c281e95690f02c7821c4de09afae7` | Fijar además versiones de librerías y procesador |
| Inferencia base | `paths`; confianza 0,20; máscara 0,50 | CPU, float32, 8 hilos como referencia temporal |
| Fusión base | Unión OR de máscaras solapadas | NoData excluido; cobertura completa del dominio |
| Conversión base | 2 m; umbral raster 0; cierre 1 px; mínimo aislado 20 m | Igual para comparar solo inferencia |
| Evaluación base | Paso GT 2 m; tolerancia principal 10 m; curva 5/10/15/20/30 m | No escoger tolerancia por el mejor puntaje |

Se reutilizan los tiles completos y se recortan los resultados al dominio evaluable. No se retileará para empezar la campaña. Cambiar el recorte o recalcular el contraste al inicio alteraría varios factores simultáneamente.

Los resúmenes actuales registran que el GT combina OSM y GNSS sin filtro de clases OSM. Se tratará como referencia «plata», con posibles omisiones, duplicados cercanos y errores de posición. El orden de bandas RGB debe confirmarse con metadatos del proveedor antes de interpretar experimentos de contraste.

## 3. Evidencia previa que orienta el trabajo

| Evidencia | Resultado histórico | Decisión de planificación |
|---|---|---|
| Confianza en zona_eval | En prueba, cobertura 29,46/21,10/15,04 % para 0,20/0,35/0,50; F1 de concordancia 41,49/34,16/25,91 % | Partir de 0,20 y priorizar omisiones; no asumir que mayor confianza mejora calidad |
| Limpieza geométrica | La variante seleccionada en ajuste no mejoró en prueba | Reutilizar resultados; estudiar resolución y poda antes de repetir el mismo barrido |
| Continuidad guiada | La variante seleccionada no demostró mejora concluyente frente a 0,20 | Exigir evidencia visual y control de conexiones falsas |
| Tamaño de tile | 756 px sin mejora concluyente y mayor costo en experimento histórico GNSS | Mantener 1008 px; no trasladar sus porcentajes a zona_eval |

Fuentes locales: `outputs/evaluacion_sam_zona_confianza/0edfe6e3fc36/comparacion.json`, `python/README.md` y `bitacora/actividades/ACT-2026-11-17 Comparación de tamaño de tiles.md`.

## 4. Pipeline completo y dependencias

```text
E00 Congelar insumos, código y entorno
  ↓
E01 Auditar referencia y definir subzonas de desarrollo y evaluación
  ↓
E02 Reproducir la base y catalogar errores
  ↓
E03 Prompts → E04 Máscara → E05 Interacción confianza × máscara
  ↓
E06 Resolución de ejes → E07 Limpieza controlada
  ↓
E08 Contraste → E09 Solape → E10 Posición de grilla → E11 Contexto
  ↓
E12 Fusión de tiles → E13 Reconexión geométrica
  ↓
E14 Exportar red LineString y controlar geometría
  ↓
E15 Ablaciones y comparación de candidatos cerrados
  ↓
E16 Evaluación final local → E17 Paquete reproducible
```

Cada flecha requiere una decisión registrada: promover, conservar base, descartar o declarar inconcluso. Las ramas de contraste y teselado son condicionales: se activan si el diagnóstico muestra que esos factores explican errores relevantes. Si no aportan evidencia, se omiten y se registra la razón. El siguiente bloque hereda únicamente cambios promovidos; los candidatos alternativos se conservan para E15.

## 5. Diseño espacial dentro de la zona existente

Se mantienen dos niveles de evaluación:

1. **Seguimiento histórico.** Reutilizar el protocolo vigente para comparar con resultados anteriores. Sus bloques de prueba ya fueron consultados y se consideran diagnóstico exploratorio.
2. **Evaluación local revisada.** Seleccionar subzonas dentro de zona_eval para anotación experta, separar desarrollo y evaluación antes de examinar nuevos candidatos y congelar sus límites. La anotación inicial se hará sin superponer predicciones de SAM.

Como punto de partida, reservar aproximadamente 25 % de la superficie evaluable para evaluación y usar el resto para desarrollo. Es una meta de diseño, no una partición ya creada. Verificar representación de caminos estrechos/anchos, sombra, vegetación, terreno abierto y áreas sin caminos, sin escoger solo sectores fáciles. Los estratos pueden solaparse.

Usar polígonos contiguos separados, evitando repartir tiles adyacentes al azar. Ningún tile usado para seleccionar configuraciones debe compartir píxeles con los tiles de evaluación: comparar las huellas reales de todos los teselados propuestos, incluido el mayor contexto. Excluir las zonas de separación de las métricas. El tamaño de la separación se deriva de esas huellas, no de una distancia fija arbitraria.

El evaluador vigente no implementa esa separación ni una reserva oculta: calcula distancias antes de agregar por partición y muestra prueba en los informes. Se necesita un modo de desarrollo que no lea ni reporte la reserva, y un modo final que evalúe únicamente su dominio. Esa extensión precede a la selección formal de nuevos candidatos. El uso de embeddings o pesos preentrenados no constituye aprendizaje local; el control se aplica a los datos usados para decidir configuraciones.

Si la geometría de zona_eval no permite separación y representación suficientes, usar validación espacial anidada dentro de la misma zona, con selección interna y evaluación externa por bloque, declarando sus límites. No fabricar independencia renombrando los bloques históricos. Incluso con nueva anotación, el resultado será validación local en una imagen previamente explorada, no generalización a otras montañas.

La muestra revisada debe incluir áreas completas con caminos y fondo comprobado. Agregar una auditoría diagnóstica de omisiones y detecciones sin GT, separada de la muestra de evaluación para evitar sesgo de selección. Registrar autor, fecha, clase, visibilidad, incertidumbre y evidencia temporal. Para precisión lineal bastan ejes y zonas de fondo revisadas; para IoU/Dice de segmentación se requieren polígonos de anchura real. Para topología, se necesita un grafo revisado y nodificado.

## 6. Experimentos y criterios de avance

### E00 a E02 Preparar y explicar la base

**E00 Congelación.** Crear instantánea de zona, referencia, dominio, manifiesto, configuraciones, código y entorno. Guardar SHA-256; las rutas canónicas no son suficientes como versión. Revisar completitud de las 130 teselas y cobertura de predicciones. No regenerar ni sobrescribir salidas históricas.

**E01 Referencia y particiones.** Revisar clases y duplicidades; confirmar bandas; fijar subzonas, anotación y regla de tolerancia. Preparar el modo de desarrollo del evaluador, sin lectura ni reporte de la reserva, antes de E03. Toda corrección del GT crea nueva versión y se aplica también a la base. No desplazar el GT hacia SAM. Identificar discrepancias temporales y excluir únicamente con reglas independientes de las predicciones.

**E02 Base y diagnóstico.** Reproducir las métricas históricas sobre archivos idénticos, antes de cambiar el protocolo. En caso de diferencias superiores a 0,1 puntos porcentuales, explicar código, datos o entorno antes de avanzar; esta tolerancia es de verificación, no evidencia de mejora. Después medir la base bajo el nuevo protocolo de desarrollo.

Catalogar omisión total, corte en borde, sombra/vegetación, confusión con drenaje/roca, máscara demasiado ancha, ramificación espuria y conexión incorrecta. Registrar geometría del caso y versión de anotación. Priorizar por longitud afectada y frecuencia; el número de instancias SAM no es un indicador de calidad.

### E03 a E05 Optimizar inferencia sin cambiar tiles

**E03 Prompts.** Comparar `paths`, `trails`, `footpath` y `dirt road` con confianza 0,20 y máscara 0,50. Evaluar cada concepto separadamente y por clase. Las uniones de prompts son otra variante; no se mezclan silenciosamente. Conservar como máximo dos candidatos, incluida la base si sigue siendo competitiva.

**E04 Umbral de máscara.** En el prompt seleccionado, comparar 0,30/0,50/0,70 con confianza fija 0,20. Evaluar pérdida de huellas estrechas, ensanchamiento y continuidad. El umbral del evaluador sobre una máscara 0/1 no sustituye `mask_threshold`.

**E05 Interacción.** Comparar confianza 0,10/0,20/0,35 × máscara 0,30/0,50/0,70: nueve variantes para un prompt seleccionado. Si el mejor valor cae en un extremo, autorizar una sola ampliación acotada del rango en desarrollo, registrándola antes de ejecutarla. No repetir una búsqueda ilimitada sobre el mismo conjunto.

El código actual guarda uniones binarias e información de instancias, pero no las salidas crudas suficientes para reconstruir todos los umbrales. Para barrer sin repetir el forward se necesita un caché versionado de scores y logits de máscaras con su transformación y configuración, comprobando equivalencia con la ejecución directa. Hasta disponer de ello, presupuestar nuevas inferencias; un mosaico binario no permite recuperar instancias descartadas.

### E06 a E07 Mejorar la conversión de máscaras a ejes

**E06 Resolución.** Comparar 0,5/1/2 m de vectorización con cierre desactivado y filtro de componentes desactivado, tanto para la base de inferencia como para el candidato. Así se aísla la resolución de los efectos de limpieza. Mantener paso de referencia, dominio y tolerancias del protocolo. Registrar memoria y tiempos: a 0,5 m la grilla nominal tiene 16 veces más celdas que a 2 m para la misma extensión.

**E07 Limpieza.** En la resolución elegida, comparar sin cierre y cierre equivalente aproximadamente a 2 m, con mínimos aislados 0/20/50 m. Convertir el cierre a píxeles y registrar el soporte físico real del operador: una iteración no equivale directamente a un hueco máximo recuperable. El filtro vigente aproxima longitud mediante píxeles × resolución; no poda ramas dentro de componentes grandes. Una poda de ramas necesita implementación separada y evaluación de pérdida de bifurcaciones reales.

### E08 a E12 Optimizar la entrada y los bordes si el diagnóstico lo justifica

**E08 Contraste.** Comparar p2–p98 con p1–p99 global por banda, manteniendo ventanas y orden RGB confirmado. Para comparabilidad histórica reutilizar los límites registrados; para el nuevo protocolo estimar límites solo en desarrollo y aplicarlos sin recalibrar a evaluación. Contraste local queda como ampliación posterior. Mantener explícita esa diferencia entre protocolos.

**E09 Solape.** Comparar 64/128/256 px solicitados con tile 1008. Registrar zancada y solape efectivo horizontal/vertical del manifiesto: el teselador distribuye ventanas y puede producir valores distintos del solicitado. Conservar cobertura idéntica del dominio y el mismo contraste.

**E10 Posición de grilla.** Comparar origen vigente con desplazamiento de media zancada en ambos ejes, completando los márgenes. Medir estabilidad espacial y errores por distancia al borde. Es una comparación de dos grillas, sin ensemble en esta etapa.

**E11 Contexto.** Comparar ventanas de 756/1008/1512 px con un solape proporcional objetivo común, registrando el efectivo. Verificar tamaño de entrada del procesador: contexto y escala efectiva cambian conjuntamente al redimensionar. No interpretar la comparación como nueva resolución física del sensor. Retener 1008 si no hay ganancia práctica que compense el costo.

**E12 Fusión.** Con el teselado fijado, comparar OR con prioridad al centro del tile, asegurando cobertura en márgenes. Una votación o promedio de probabilidades necesita denominador de tiles válidos y el caché correspondiente. Registrar que cambiar fusión puede fragmentar máscaras. No llamar objetos únicos a las instancias duplicadas entre tiles.

### E13 a E17 Reconstruir y evaluar el producto final

**E13 Reconexión.** Mantener una variante sin reconexión y probar distancias máximas de 5/10/20 m con desviación angular máxima 20/40 grados. Requiere código nuevo: extremos compatibles, evidencia de imagen/soporte de máscara, bloqueo de puentes ambiguos y exportación de cada enlace añadido con su motivo. Revisar conexiones falsas en desarrollo. La continuidad guiada existente es un comparador; no sustituye este método. No usar GT para dibujar enlaces.

**E14 Red vectorial.** Exportar `LineString` desde el esqueleto, con nodos en extremos e intersecciones y aristas con longitud métrica. Conservar ciclos y bifurcaciones reales, revisar cruces aparentes y eliminar duplicados exactos. Guardar las geometrías antes y después de reconexión. Un `eje_predicho.tif` no completa esta etapa.

**E15 Ablaciones.** Comparar base original, inferencia optimizada con conversión base, inferencia base con conversión optimizada, combinación y combinación con reconexión. Esto separa aportes e interacciones. Congelar un candidato principal y uno de menor costo usando solo desarrollo. Documentar las variantes omitidas y la regla de desempate.

**E16 Evaluación local final.** Ejecutar base y los dos candidatos cerrados en la misma reserva anotada y con idéntico protocolo. Informar cambios pareados, incertidumbre y errores por estrato. Sin reajustar parámetros tras ver estos resultados. Una iteración posterior se registra como nueva campaña exploratoria; no se reutiliza esta reserva como prueba intacta.

**E17 Entrega.** Empaquetar red, máscaras, configuraciones, hashes, código, entorno, mapas de errores, tablas y decisiones. Reproducir la base y la variante final desde esas copias. Entregar una conclusión que permita tanto promover una mejora como conservar la base si no hay evidencia suficiente.

## 7. Métricas y regla de selección

| Nivel | Indicador principal | Complementarios |
|---|---|---|
| GT auxiliar completo | Cobertura lineal a 10 m | Concordancia, F1 exploratorio, longitud sin verificar, curvas de tolerancia |
| Subzonas revisadas | F1 lineal por tolerancia sobre ejes revisados y dominio exhaustivo | Recuperación y precisión lineal; omisiones por clase; revisión de discrepancias |
| Continuidad | Longitud de huecos y enlaces correctos/incorrectos | Componentes por km²; extremos; APLS solo con grafo GT adecuado |
| Localización | Mediana y P95 condicionados a detección | Reportar siempre junto con recuperación |
| Costo | Tiempo total por km² único evaluado | Inferencia/mosaico/ejes/evaluación por separado; memoria máxima y disco |

Regla operativa para **promover en desarrollo**: buscar al menos +3 puntos porcentuales de recuperación y una pérdida de precisión lineal no mayor a 2 pp en la muestra revisada; exigir que no aumente la tasa revisada de conexiones falsas. Antes de tener anotación, aplicar esa regla a cobertura/concordancia solo para preselección provisional. El F1 de concordancia del evaluador ordena candidatos exploratorios; no sustituye la regla científica ni la revisión.

Regla alternativa de eficiencia: pérdida de F1 lineal revisado no mayor a 1 pp y reducción de tiempo total de al menos 25 %. Si el tiempo supera dos veces la base, mantener el candidato como rama de mayor calidad, separado del candidato eficiente. Estos márgenes deben fijarse en E01 antes de abrir nuevos resultados; cualquier cambio posterior se registra como nueva versión del plan.

En evaluación final, reportar efecto e IC pareado del 95 %, además de esos márgenes. Si el intervalo incluye cero, declarar resultado inconcluso bajo ese procedimiento. El bootstrap espacial actual de 500 m, 1000 remuestreos y semilla 42 es un punto de partida: revisar autocorrelación y número de bloques disponibles; no contar píxeles como réplicas independientes ni prometer significancia con una zona pequeña. Limitar las comparaciones finales a los candidatos cerrados; la búsqueda previa no se presenta como múltiples descubrimientos confirmatorios.

El evaluador base calcula IC pareados de cobertura y concordancia, no de F1 para cualquier corrida. Extender la agregación pareada para el nuevo indicador antes de E16. Las métricas auxiliares de corredores no sustituyen la referencia de ejes ni la anotación de superficie real.

## 8. Trazabilidad de cada corrida

El [registro de experimentos](optimizacion/experimentos.csv) es la cola de trabajo. Sus dependencias obligatorias siempre se completan; las dependencias condicionales se completan o se cierran explícitamente como omitidas antes de continuar. La [plantilla de corrida](optimizacion/plantilla_corrida.json) define los campos que deberá completar el orquestador. Es una plantilla documental, no un archivo ejecutable de SAM ni una implementación del pipeline.

Convenciones propuestas:

```text
configs/optimizacion/<campana>/<experimento>/<variante>.toml
outputs/optimizacion/<campana>/
  insumos/                   # instantánea y hashes; creada en E00
  particiones/               # dominios de desarrollo, separación y evaluación
  referencia/                # versiones plata y revisada
  <experimento>/<run_id>/
    registro.json            # procedencia y estado
    inferencia.toml           # configuración efectiva, si aplica
    evaluacion.toml           # configuración efectiva
    logs/                    # stdout, stderr y tiempos
    mascaras/                # tiles y mosaico o referencia inmutable a caché
    ejes/                    # raster, vectores y enlaces añadidos
    evaluacion/              # protocolo y tablas del evaluador
    decision.md              # comparación con padre y razón de promoción
  entrega/                   # red final y reproducción
```

El identificador de experimento expresa la pregunta (`E04`); `run_id` identifica una ejecución concreta. Registrar también variante, ejecución padre, versión del protocolo, ID producido por el evaluador y hash de configuración/datos/código. Un mismo experimento puede tener múltiples variantes y repeticiones. El hash debe cubrir dependencias reales, no solo el script de entrada. Un cambio de referencia invalida las comparaciones afectadas y obliga a reevaluar la base bajo la nueva referencia.

Como este directorio actualmente no tiene repositorio Git, la captura inicial del código debe usar copias y SHA-256; el commit puede quedar vacío hasta que exista control de versiones. Registrar versiones de Python, Torch, Transformers, Rasterio y demás dependencias, procesador, dispositivo, dtype, hilos y semillas.

Estados: planificado → preparado → ejecutando → completado → evaluado → promovido / descartado / inconcluso. Los errores pasan a fallido, conservando log y causa. El plan documental no cambia automáticamente ninguno de esos estados.

Una corrida escribe primero en carpeta temporal, verifica productos y recién entonces marca completado. Reanudar solo tareas con entradas y configuración idénticas; si cambia un hash, crear otra ejecución. No sobrescribir carpetas históricas ni marcar como cero un tile que falló. Se puede reutilizar una inferencia solo cuando coinciden sus dependencias; registrar explícitamente el caché reutilizado.

## 9. Implementación y controles por etapa

| Etapa | Reutilización actual | Desarrollo necesario |
|---|---|---|
| Inventario y tiles | Manifiestos, metadatos, `tile_pleiades.py` | Instantáneas, hashes completos y grillas desplazadas |
| Inferencia | `run_sam3.py` y configuraciones TOML | Caché de salidas crudas y medición uniforme de recursos |
| Mosaico | `merge_sam3_masks.py` | Fusión por centro/voto, control de cobertura |
| Ejes y evaluación | `evaluate_routes.py` y barridos | Modo desarrollo sin reserva, nuevos dominios, indicadores revisados |
| Continuidad | `build_sam_continuity.py` | Enlaces por extremos/orientación y control de conexiones falsas |
| Producto vectorial | Esqueletos raster existentes | Exportador de red, nodificación y atributos |
| Orquestación | Scripts de campañas existentes como referencia | Ejecutor secuencial con dependencias, estados, caché y reanudación |

Controles obligatorios al ejecutar: geometría/CRS y cobertura válidos; alineación de grillas; NoData consistente; equivalencia de máscaras entre ejecución directa y caché; misma población evaluada entre variantes; exclusión efectiva de la reserva en desarrollo; integridad de nodos/aristas y conservación de bifurcaciones en exportación. Para código nuevo usar casos pequeños con huecos, cruces, diagonales, ciclos, márgenes y teselas fallidas; no limitarse a comparar métricas globales.

Los comandos existentes de `python/README.md` sirven para ejecutar etapas individuales. `python/run_optimization.py` implementa las etapas automáticas iniciales E00–E02; no ejecuta todavía todo el plan. No ejecutar sin adaptación los preparadores de campañas históricas: algunos escriben en sus carpetas canónicas.

## 10. Presupuesto y primera secuencia de trabajo

La corrida histórica de 130 tiles costó aproximadamente 7,2 minutos en CPU por configuración de un prompt. Es una referencia de planificación, no un compromiso: cambian tiempos por prompt, salida, disco y carga. El caché puede evitar forward repetidos para umbrales, pero se medirá antes de extrapolar ahorros.

El núcleo E03–E05 comprende cuatro variantes de prompt, tres de máscara y nueve de interacción; hay combinaciones repetidas que deben deduplicarse. Sin caché son hasta 16 evaluaciones nominales, del orden de dos horas de inferencia con la referencia histórica, más preparación y posproceso. La prueba de tamaño 1512 conserva su propio presupuesto: reducir cantidad de tiles no garantiza por sí solo menor costo total. La anotación y auditoría humana se presupuestan aparte.

Realizar primero un lote corto de desarrollo estratificado para comprobar que cada rama funciona y medir recursos. Los candidatos que superen ese control se evalúan en todo desarrollo. Si un bloque no aporta mejora práctica, conservar su entrada y cerrar esa rama. No ejecutar el producto cartesiano de todos los factores.

Orden inmediato:

1. E00: congelar zona, GT, máscaras base, código y entorno.
2. E01: definir clases, revisar referencia y preparar subzonas/anotación dentro de zona_eval.
3. E02: reproducir base y generar catálogo espacial de errores.
4. Implementar modo desarrollo del evaluador y registro de corridas.
5. E03–E05: optimizar prompts y umbrales con tiles existentes.
6. E06–E07: optimizar extracción de ejes; decidir si activar E08–E13.

## 11. Condiciones de cierre

La campaña termina con una comparación reproducible entre base y candidatos, no con la obligación de que gane una variante nueva. Cada experimento debe tener estado, evidencia y decisión; la red final debe enlazar cada arista con su corrida y conservar sus enlaces añadidos identificables. Entregar tabla por clase y condición, mapas de omisiones/conexiones, costo total y límites de la referencia.

Si no mejora la recuperación en los sectores revisados, conservar la base y usar el catálogo de fallos para decidir una siguiente campaña: anotación adicional, ajuste supervisado o comparación con otro modelo. Esa ampliación queda fuera del alcance de esta optimización zero-shot en zona_eval.

## 12. Documentación de apoyo

- [Guía vigente de evaluación](../pipelines/evaluacion/README.md).
- [Preparación y campañas previas](../../python/README.md).
- [Configuración histórica de confianza](../../python/eval_sam_zona_confianza_config.toml).
- [Paquete de continuidad](../../outputs/post-procesos/continuidad-guiada/README.md).
- [Registro de decisiones](PRY-02%20Registro%20de%20decisiones.md).
