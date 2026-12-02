# Combinación de máscaras SAM guiada por continuidad

Experimento de posprocesamiento realizado el 26 de noviembre de 2026 sobre zona_eval, con el GT combinado OSM y GNSS. Se probaron ocho combinaciones y se compararon con las tres máscaras de confianza originales. No se volvió a ejecutar SAM ni se modificaron sus pesos.

La mejor candidata por F1 en ajuste fue **semilla035_sin_limite**, pero no demuestra una mejora del F1 en prueba frente a la base de confianza 0,20. Se conserva como candidata de continuidad; la base no se sustituye automáticamente.

## Qué se hizo

1. Reutilizar las máscaras binarias de SAM con confianza 0,20, 0,35 y 0,50, generadas sobre los mismos 130 tiles de 1008 px, prompt `paths` y umbral de máscara 0,50.
2. Llevar las máscaras a la grilla de evaluación de 2 m mediante remuestreo máximo, recortadas a la máscara válida de zona_eval.
3. Usar 0,20 como soporte permisivo y 0,35 o 0,50 como semillas.
4. Calcular la distancia geodésica mínima desde las semillas, recorriendo únicamente píxeles del soporte. Se usaron ocho vecinos y longitudes euclidianas de paso en metros.
5. Conservar píxeles alcanzables hasta 20, 50 o 100 m, o sin límite. Sin límite equivale a conservar componentes conectados de 0,20 que contienen alguna semilla.
6. Aplicar el mismo posprocesamiento base a cada máscara: cierre, esqueletización y filtro de componentes aisladas. Evaluar contra el mismo GT y escoger por F1 en ajuste.

El GT no intervino en la generación de las máscaras; solo en la evaluación y selección de parámetros en ajuste. El método no cruza huecos ausentes en la máscara 0,20 ni controla el ancho: puede conservar manchas conectadas a una semilla.

## Parámetros

| Parámetro | Valor |
|---|---|
| Máscara de soporte | Confianza 0,20 |
| Semillas | Confianza 0,35 o 0,50 |
| Extensión geodésica máxima | 20, 50, 100 m o sin límite |
| Combinaciones nuevas | 8 |
| Referencias de comparación | 0,20, 0,35 y 0,50 por separado |
| Resolución y paso de muestreo | 2 m |
| Vecindad de propagación | 8 vecinos |
| Cierre posterior | 1 píxel |
| Mínimo de componente aislada | 20 m, aproximado como número de píxeles × resolución |
| Tolerancia principal | 10 m |
| Tolerancias adicionales | 5, 15, 20 y 30 m |
| Mínimo de hueco | 10 m |
| Bloques de partición | 2000 m; fracción objetivo de prueba 0,50; semilla 42 |
| Incertidumbre | Bootstrap pareado, bloques de 500 m, 1000 remuestreos, IC 95 %, semilla 42 |
| Criterio de selección | Mayor F1 de concordancia en ajuste |
| Protocolo ejecutado | `0edfe6e3fc36` |

La fracción objetivo corresponde a la asignación de bloques; no garantiza exactamente la mitad de longitud GT en cada partición. El GT tiene 512 entidades y aproximadamente 68,18 km; se evalúan unos 68,17 km válidos dentro del dominio. La copia Shapefile se utiliza porque el evaluador admite ese formato; tiene las mismas geometrías que el GeoPackage.

## Resultados principales

Los porcentajes siguientes corresponden a longitudes, no a número de caminos ni píxeles correctos. Las tres referencias reprodujeron exactamente sus resultados anteriores.

| Variante | F1 ajuste | Cobertura prueba | Concordancia prueba | F1 prueba | Huecos prueba km |
|---|---:|---:|---:|---:|---:|
| sam3_zona_c020 | 61.76 % | 29.46 % | 70.09 % | 41.49 % | 25.41 |
| sam3_zona_c035 | 68.08 % | 21.10 % | 89.79 % | 34.16 % | 28.49 |
| sam3_zona_c050 | 63.02 % | 15.04 % | 93.46 % | 25.91 % | 30.67 |
| semilla035_sin_limite | 71.99 % | 26.37 % | 81.45 % | 39.84 % | 26.55 |

- **Cobertura:** proporción de longitud GT con predicción a 10 m o menos.
- **Concordancia:** proporción de longitud predicha próxima al GT. Las trazas restantes quedan sin verificar; no son automáticamente falsos positivos.
- **F1 de concordancia:** media armónica de cobertura y concordancia; criterio exploratorio de selección.
- **Huecos:** longitud acumulada de tramos GT no recuperados, contando huecos de al menos 10 m. No es una medida completa de conectividad de una red navegable.

La candidata recupera más GT que 0,35 sola, pero conserva menor concordancia. Frente a 0,20 sola gana concordancia y pierde cobertura. Las ocho combinaciones completas están en [resumen_continuidad.csv](resumen_continuidad.csv); los valores CSV se guardan como fracciones entre 0 y 1.

## Incertidumbre de las diferencias

Diferencia de F1 en prueba: candidata seleccionada menos cada referencia.

| Referencia | Diferencia F1 | IC espacial 95 % |
|---|---:|---:|
| sam3_zona_c020 | -1.65 pp | [-5.04; +1.20] pp |
| sam3_zona_c035 | +5.68 pp | [-0.52; +13.47] pp |
| sam3_zona_c050 | +13.93 pp | [+6.34; +21.94] pp |

El intervalo frente a 0,20 incluye cero: no se demuestra una mejora de F1 sobre la base. Frente a 0,35 también incluye cero. Frente a 0,50 hay aumento bajo este remuestreo. Son comparaciones exploratorias sin corrección por múltiples pruebas; los bloques pueden mantener dependencia espacial. Esta misma zona de prueba ya se ha consultado en experimentos anteriores: no es una nueva prueba independiente.

## Tiempos

- Generación conjunta de las ocho máscaras: **3.61 s**.
- Recálculo de las once variantes y generación del informe base: **6.97 s**.
- Inferencia SAM nueva: **ninguna**; se reutilizaron máscaras previas.

Son mediciones únicas, sin incluir la preparación de esta carpeta ni la auditoría adicional del informe. Los cálculos de distancias se comparten entre límites de extensión; no representan ocho inferencias independientes.

## Archivos y organización

- [informe.html](informe.html): informe completo con curvas, métricas y diferencias.
- [resumen_continuidad.csv](resumen_continuidad.csv): ranking de las once variantes.
- [diferencias_seleccionada.csv](diferencias_seleccionada.csv): diferencias e intervalos frente a las tres referencias.
- [seleccion_continuidad.json](seleccion_continuidad.json): criterio y combinación seleccionada.
- [mejor_continuidad.tif](mejor_continuidad.tif): máscara seleccionada por ajuste.
- [mejor_eje.tif](mejor_eje.tif): eje de esa máscara; ambos tienen estilo QML para QGIS.
- `mascaras/`: ocho máscaras generadas y registro del método.
- `insumos/`: copias del GT, zona, dominio y máscaras de referencia con sus registros de inferencia.
- Carpetas `semilla*` y `sam3_zona*`: eje predicho, curvas, estratos, bloques y resumen de cada variante.
- `metodo.json`, `protocolo.json`, `tiempo_evaluacion.json`: método, protocolo y mediciones originales.
- `configuracion.toml`: configuración exacta de la ejecución original; conserva sus rutas originales.
- `configuracion_paquete.toml`: configuración que utiliza las copias de esta carpeta.
- Archivos `.py`: copias del código utilizado para consulta y trazabilidad. Para ejecutar, usar los scripts de `python/` desde la raíz del proyecto.
- `inventario.json`: huellas SHA256 de los archivos del paquete.

## Repetir la evaluación con los insumos conservados

Desde la raíz del repositorio:

```bash
python/.venv/bin/python python/evaluate_routes.py --config outputs/post-procesos/continuidad-guiada/configuracion_paquete.toml --dry-run
python/.venv/bin/python python/evaluate_routes.py --config outputs/post-procesos/continuidad-guiada/configuracion_paquete.toml
```

La segunda orden guarda una reevaluación en `reevaluaciones/`, sin reemplazar este informe. El cambio de rutas en la configuración genera otro identificador de protocolo aunque las geometrías, máscaras y parámetros sean equivalentes. La ampliación interpretativa del informe requiere el script de resumen y sus registros de tiempo; no se genera automáticamente con el evaluador base.

Las ubicaciones anteriores `outputs/evaluacion_sam_continuidad/0edfe6e3fc36` y `outputs/sam3_continuidad` se conservan como fuentes históricas. Esta carpeta reúne una copia de resultados e insumos; no se volvieron a calcular métricas durante su organización.
