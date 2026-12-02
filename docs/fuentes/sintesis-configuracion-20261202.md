---
tipo: sintesis-experimental
id: SINT-01
fecha: 2026-12-02
tags: [sam3, optimizacion, decision, transferencia, validacion]
---

# Configuración SAM3 seleccionada y transferencia a la escena general

↑ [[00 Maestro - Acceso Montaña]] · [[PRY-04 Plan de optimización SAM3 en zona_eval]] · [[README|Documentación de la optimización]] · [[PRY-02 Registro de decisiones]]

## Conclusión ejecutiva

Para un primer procesamiento de la escena general se recomienda congelar como **candidato operativo de desarrollo** la configuración `trails`, confianza 0,20, máscara 0,50, ejes en grilla de 2 m, cierre morfológico de una iteración, eliminación de componentes aislados con longitud aproximada menor a 20 m, fusión OR y sin reconexión automática. Mantener `paths` como comparador.

La recomendación responde al mayor F1 exploratorio y la mayor concordancia lineal observados en desarrollo, con una pérdida pequeña de cobertura respecto de `paths`. No significa que la red esté validada contra todos los caminos reales ni que sea segura o transitable. La referencia utilizada es auxiliar OSM+GNSS, incompleta y no revisada independientemente. La reserva no se evaluó.

La experimentación automática prevista para las ramas activadas de desarrollo está cerrada. **La validación científica aún no está completa**: E01/E02 requieren revisión experta, E08 requiere procedencia radiométrica, y E16 requiere anotación independiente y acta de candidatos antes de consultar la reserva.

## Configuración que se propone congelar

| Componente | Valor para el piloto | Alcance y cautela |
| --- | --- | --- |
| Modelo | SAM 3, revisión congelada `3c879f39826c281e95690f02c7821c4de09afae7` | Mantener modelo, entorno y preparación registrados; un checkpoint distinto abre una nueva variante. |
| Prompt | `trails` | Fue el mejor candidato conjunto por F1/concordancia en desarrollo; `paths` conserva algo más de cobertura y queda como comparación. |
| Confianza | 0,20 | No es una probabilidad calibrada de que cada píxel o camino sea verdadero. |
| Umbral de máscara | 0,50 | Conserva el mayor F1 observado en la grilla de confianza × máscara. |
| Preparación/teselado | Tiles de 1008 px; solape solicitado de 128 px; contraste global p2–p98 por banda | Repetir el mismo procedimiento y registrar el solape efectivo y cobertura. El orden RGB de las bandas no está confirmado. |
| Resolución fuente y eje | Máscara en grilla nativa del archivo; extracción de ejes a 2 m | El tamaño de celda de 0,5 m del mosaico no demuestra resolución efectiva ni exactitud posicional de 0,5 m. |
| Limpieza | Cierre 1 iteración; mínimo aislado 20 m | A 2 m, cierre es una operación de grilla, no una garantía de unir huecos de longitud máxima 2 m. El filtro aproxima tamaño de componente como píxeles × resolución; no poda ramas individuales. |
| Fusión | OR | Conserva toda detección válida de los tiles; en esta escena fue mejor que centro/mayoría para el F1 y cobertura seleccionados. |
| Reconexión | Desactivada | Ninguno de los seis ajustes propuestos en E13 pasó los controles; no completar líneas por intuición ni usar GT para enlazar. |
| Salida | Red `LineString` con nodos, aristas y procedencia, en CRS métrico apropiado | Para la zona actual EPSG:32719; al ampliar territorio, confirmar un CRS métrico adecuado al área. No denominarla red de acceso validada. |

Los valores de contraste, tamaño de tile y solape se mantienen para reproducir la entrada experimental, no porque hayan ganado una comparación nueva en esta campaña. E08 no se ejecutó por falta de procedencia que vincule bandas/productos con el mosaico. El mosaico tiene celdas de archivo de 0,5 m; los seis índices multiespectrales disponibles declaran 2 m y su relación no está documentada. No se afirma pansharpening, orden RGB ni resolución efectiva.

## Lógica del pipeline, de insumo a red

1. **Raster y área válida.** Se parte del mosaico Pléiades y de la máscara espacial de la zona. La grilla del archivo es de 0,5 m; se conservan CRS, NoData y transformación, sin traducir ese tamaño de celda a exactitud o detalle real.
2. **Preparación y ventanas.** Los valores por banda se estiran globalmente entre p2 y p98 a la entrada de 8 bits, y se usan ventanas de 1008 px con solape solicitado de 128 px. El manifiesto debe reportar el solape efectivo porque no siempre coincide exactamente con el solicitado.
3. **Inferencia y selección de máscara.** SAM 3 procesa cada tile con `trails`; se mantiene confianza 0,20 y umbral de máscara 0,50. Se conserva la misma serialización de canales usada en campaña; su orden semántico no se declara RGB mientras falte procedencia.
4. **Recorte y mosaico.** Se excluye el exterior de dominio válido en grilla nativa antes de agregar. La unión OR conserva detecciones de cualquier tile válido; NoData no se cuenta como fondo. E12 verificó que la reconstrucción OR coincide píxel a píxel con el control en desarrollo.
5. **Extracción de ejes.** La máscara se lleva a la grilla de procesamiento de 2 m, se esqueletiza y se aplica el cierre de una iteración y el filtro mínimo aproximado de 20 m. Esta etapa reduce costo y estabiliza la conversión evaluada, pero puede perder trazos pequeños; el filtro elimina componentes, no ramas.
6. **Reconstrucción topológica.** El esqueleto se convierte en nodos y aristas `LineString`, contrayendo cadenas de grado 2 y conservando arcos, ciclos y bifurcaciones geométricas. No se añaden enlaces automáticos.
7. **Evaluación.** El mismo GT auxiliar se muestrea a paso 2 m y se compara a tolerancia principal 10 m, con curva adicional 5/10/15/20/30 m. Esta comparación sirve para escoger candidatos en desarrollo; no sustituye una referencia exhaustiva e independiente.

## Qué muestran los resultados comparables

El GT original tiene 512 segmentos y 68,184 km, combinando 149 segmentos GNSS y 363 OSM; la composición y completitud requieren auditoría experta. El dominio de desarrollo contiene 23.448 muestras y 46,592 km evaluables. La partición propone 11,854 km² de desarrollo, 4,473 km² de reserva y 1,564 km² de separación. La reserva es una propuesta geométrica, no una muestra cuya representatividad haya quedado certificada.

| Configuración de prompt | Cobertura de referencia | Concordancia de predicción | F1 de concordancia exploratorio | Predicción sin verificar |
| --- | ---: | ---: | ---: | ---: |
| `trails`, 0,20/0,50; limpieza histórica | 47,21 % | 89,18 % | **61,74 %** | 1,558 km |
| `paths`, conversión histórica | **48,32 %** | 62,45 % | 54,49 % | 8,031 km |

En estos puntos, `trails` aporta 7,26 pp más de F1 exploratorio y 26,73 pp más de concordancia, con 1,11 pp menos de cobertura que `paths`. Produce 14,402 km frente a 21,388 km de `paths`. Esa menor longitud no demuestra por sí sola mejor precisión: el GT puede omitir rutas y la longitud no verificada no equivale a falsos positivos. Las cifras son resultados de desarrollo y no son métricas de clasificación de píxeles.

El F1 aquí es una combinación exploratoria de cobertura y concordancia lineal a una tolerancia operacional principal de 10 m. No mide por sí solo conectividad de grafo, completitud exhaustiva, exactitud posicional verdadera ni accesibilidad. Los intervalos se estimaron con bloques de 500 m, 1000 remuestreos y semilla 42; no incluyen error de anotación ni ajuste por comparaciones múltiples.

## Opciones evaluadas, ventajas y límites

| Etapa | Opciones y evidencia | Ventaja de la selección | Costo o límite que queda visible |
| --- | --- | --- | --- |
| E03 Prompt | `paths`, `trails`, `dirt road`, `footpath` | `trails` tuvo el mayor F1 observado y concordancia; `paths` se retiene para no esconder la alternativa de mayor cobertura. | `trails` cubre menos GT que `paths`; las etiquetas de referencia no tienen revisión de clases/visibilidad. |
| E04 Máscara | 0,30 / 0,50 / 0,70 con confianza 0,20 | 0,50 conserva el mejor F1; 0,30 aumenta cobertura solo 1,10 pp, pero baja concordancia 51,23 pp y F1 19,23 pp; 0,70 aumenta concordancia, pero reduce cobertura 1,63 pp y F1 puntual 0,63 pp. | 0,70 puede interesar si se prioriza una salida más conservadora, pero no cumple el objetivo de más recuperación y su cambio de F1 fue inconcluso. |
| E05 Interacción | Confianza 0,10 / 0,20 / 0,35 × máscara 0,30 / 0,50 / 0,70 | 0,20/0,50 tuvo el mayor F1 de la grilla y ninguna alternativa cumplió la regla de promoción. | 0,10/0,50 logra más cobertura, pero acumula 78,87 km sin verificar y 17,85 % de concordancia. 0,35 reduce demasiado la cobertura. La confianza no está calibrada como probabilidad. |
| E06 Resolución | Ejes a 0,5 / 1 / 2 m, sin limpieza | 2 m tuvo el mayor F1 puntual en ambos prompts, con bastante menos costo de extracción que 0,5 m. | Una corrida de tiempo/memoria por variante no es benchmark universal. La grilla más fina no implica más detalle óptico o mayor exactitud de referencia. |
| E07 Limpieza | Cierre 0/1 × mínimo 0/20/50 m × dos prompts | Se conserva el control histórico c1/min20 y se mantiene comparabilidad con etapas previas. min50 reduce cobertura; min0 agrega algo de cobertura. | En `trails`, c1/min0 tiene el mayor F1 puntual: 61,80 % frente a 61,74 % (Δ +0,062 pp; IC pareado 95 % −0,298 a +0,577 pp). Su cobertura sube 0,42 pp y concordancia baja 1,22 pp frente al control. No alcanza +3 pp de cobertura; no hay mejora práctica demostrada. |
| E08 Contraste | p2–p98 frente a p1–p99 planificado | Mantener p2–p98 permite seguir el protocolo que produjo la evidencia actual. | No se ensayó una alternativa: faltan metadatos de procedencia y orden de bandas para atribuir el cambio a una causa radiométrica interpretable. |
| E09/E10 Teselado | Solape y grilla desplazada, condicionales | No añadir una fuente de variación sin indicio suficiente; el diagnóstico disponible no activó la rama. | Solo 33 muestras de referencia quedaron en el grupo cercano a bordes; el diagnóstico no demuestra que los bordes nunca afecten otros contextos. Si cambian tamaño/origen de tile, volver a comprobar cobertura y separación de huellas. |
| E11 Contexto | Ventanas 756/1008/1512 px, condicional | Conservar 1008 px facilita reproducir la entrada comparada. | No hubo errores revisados atribuibles a falta de contexto. Un ensayo futuro también cambiaría el reescalado del procesador, no solo el tamaño físico de la ventana. |
| E12 Fusión | OR / centro / mayoría | OR reproduce el control; obtuvo 47,21 % de cobertura y F1 61,74 %. | Centro/mayoría mejoraron concordancia a costa de cobertura y F1; no se prefieren para el objetivo compuesto definido. |
| E13 Reconexión | Seis combinaciones de distancia 5/10/20 m y ángulo 20/40° | Desactivar reconexión evita enlaces no sustentados por las reglas probadas. | Se evaluaron 54 pares-casos (20 pares únicos), ninguno aceptado. Esto no demuestra ausencia de cortes reales; el método puede ser conservador. |
| E14 Red | Grafo `LineString` de `trails` y `paths` | Se conservan los arcos raster y la longitud al contraer cadenas de grado 2. | El control es geométrico 2D, no valida cruces reales, conectividad de terreno, acceso público o transitabilidad. |
| E15 Cierre | Ablaciones/equivalencias; dos candidatos congelados | Quedan `paths` como comparador y `trails` como candidato principal. Las copias equivalentes se etiquetan, no se cuentan como evidencia independiente. | No quedó un candidato de eficiencia independiente que demuestre simultáneamente pérdida ≤1 pp de F1 y reducción ≥25 % del tiempo total. E06 solo mide el costo de extracción de ejes. |
| E16/E17 | Validación local preparada; paquete de desarrollo reproducido | E17 permite reproducir el posprocesamiento desde copias sin reejecutar SAM. | E16 no se ejecutó. La reproducción de máscaras/ejes no reproduce la inferencia SAM; requiere checkpoint y preparación fijados. |

## ¿Está terminada la experimentación?

**Sí, en un sentido acotado:** se cerró la búsqueda automatizada en el dominio de desarrollo para las ramas obligatorias y las ramas condicionales que se activaron en el diseño: prompts, umbrales, interacción confianza × máscara, resolución, limpieza, fusión, diagnóstico de reconexión, exportación y ablaciones. Se conserva código, configuración, resultados y hashes en `zona_eval_20261126_v1`.

**No, si “terminada” significa validada científicamente o exhaustiva:** E01/E02 no tienen adjudicación experta; E08 está pendiente de procedencia; E09–E11 no fueron ejecutadas por criterios condicionales; E16 no tiene referencia independiente ni evaluación de reserva. No se compararon otros modelos/checkpoints, aprendizaje local, contraste local, cambios de contexto/teselado no activados ni una prueba independiente de topología. Esta campaña no demuestra un óptimo global de SAM3.

## Condiciones para pasar a la escena general

1. Congelar la configuración de la tabla como **candidato de piloto**, con `paths` como control. No recalibrar umbrales mirando solo la escena completa; eso convertiría la transferencia en una nueva búsqueda.
2. Aplicar el mismo producto y preparación de imagen, registrar escena, fuente, fechas, CRS, transformación, canales, NoData, estiramiento, huellas, solape efectivo y tiles fallidos. No inferir RGB o resolución efectiva de la transformación del GeoTIFF.
3. Reproyectar el AOI a un CRS métrico adecuado. Recortar el soporte al dominio válido antes de agregar a la grilla de 2 m; fusionar solo donde haya tiles válidos y guardar denominador/cobertura para que NoData no se convierta en ausencia.
4. Entregar máscara, eje, red vectorial, configuración efectiva, hashes, tiempo/memoria por etapa y mapas de errores. Mantener el área ampliada como aplicación del candidato, no como validación independiente si no tiene anotación propia.
5. Antes de afirmar que la red está cerca de la verdad, completar revisión de referencia/clases y una anotación independiente exhaustiva de ejes visibles, fondo y ambigüedad en subzonas representativas. Justificar tolerancia y candidatos antes de abrir la reserva y luego ejecutar E16 sin reajuste.

Si el piloto general revela una falla, registrarla primero como evidencia de transferencia. Cualquier ajuste de parámetros se versiona como nueva campaña y requiere otra muestra independiente para evaluación final.

## Evidencia y registros

- Índice y estado por etapa: [informes_v2/index.md](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/index.md).
- Registro machine-readable: [experimentos.csv](experimentos.csv).
- Configuración, métricas y producto: [entrega_desarrollo_v2](../../../outputs/optimizacion/zona_eval_20261126_v1/entrega_desarrollo_v2/README.md).
- Controles y decisiones: [E04](../../../outputs/optimizacion/zona_eval_20261126_v1/E04_decision_v1/decision.md), [E05](../../../outputs/optimizacion/zona_eval_20261126_v1/E05_decision_v1/decision.md), [E06](../../../outputs/optimizacion/zona_eval_20261126_v1/E06_decision_v1/decision.md), [E07](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E07.md), [E12](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E12.md), [E13](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E13.md), [E15](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E15.md) y [E16](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E16.md).

Los informes y la entrega verifican procedencia de archivos y reproducibilidad técnica dentro de su alcance; los hashes no certifican que la referencia represente la verdad del terreno.
