---
tipo: actividad
fecha: 2026-11-17
estado: hecho
relacionado: [PIPE-01, PIPE-02, TF-06]
tags: [actividad, sam3, tiles, sensibilidad, evaluacion]
---

# ACT-2026-11-17 · Comparación de tamaño de tiles

↑ [[00 Maestro - Acceso Montaña]] · Pipelines: [[PIPE-01 Identificación de rutas con SAM3]] y [[PIPE-02 Evaluación de rutas]]

## Pregunta

¿Cómo cambia la detección de senderos al reducir el campo visual de cada tile, manteniendo el raster original, modelo, prompt, umbrales y protocolo de evaluación?

## Diseño

| Variable | Línea de base | Variante |
| --- | ---: | ---: |
| Tamaño nominal del tile | 1008 × 1008 px | 756 × 756 px |
| Superficie nominal a 0,5 m/px | 504 × 504 m | 378 × 378 m |
| Solape solicitado | 128 px | 128 px |
| Solape horizontal efectivo | 143–144 px | 134–135 px |
| Solape vertical efectivo | 175–176 px | 146–147 px |
| Tiles con al menos un píxel válido | 361 | 670 |
| Prompt / confianza / máscara | `paths` / 0,2 / 0,5 | iguales |
| Modelo | `facebook/sam3`, revisión `3c879f39826c281e95690f02c7821c4de09afae7` | igual |
| Contraste RGB por banda | p2–p98, límites 234–728 / 313–663 / 407–672 | iguales |
| Tiempo de inferencia en CPU | 20,0 min | 51,4 min |

La resolución de la imagen fuente permanece **0,5 m/px**. El [procesador de SAM 3 en Transformers](https://huggingface.co/docs/transformers/main/model_doc/sam3) redimensiona ambos tamaños a **1008 × 1008** para el modelo: la variante de 756 px se interpola y muestra menos contexto geográfico, sin añadir detalle a Pléiades. Se mantienen las máscaras originales por tile y se fusionan con la misma regla OR. El solape efectivo varía porque el teselador distribuye las ventanas entre los extremos del recorte; la tabla cuantifica esa diferencia.

Se evalúan los mosaicos completos con `python/eval_tiles_756_config.toml` y el mismo ID de protocolo GNSS. El criterio de selección usa bloques de ajuste; la comparación científica de prueba reporta cobertura, concordancia y kilómetros no verificados con curvas de tolerancia e IC espaciales. La referencia GNSS incompleta impide llamar «falsos positivos» a las detecciones lejanas.

## Comandos

```bash
python/.venv/bin/python python/tile_pleiades.py --tile-size 756 --overlap 128 --output-dir insumos/pleiades/tiles_756
python/.venv/bin/python python/run_sam3.py --config python/sam3_tiles_756_config.toml
python/.venv/bin/python python/merge_sam3_masks.py --run-dir outputs/sam3_paths_756
python/.venv/bin/python python/evaluate_routes.py --config python/eval_tiles_756_config.toml
```

## Resultado

[Informe comparativo](../../outputs/evaluacion/101bc12e53fa/informe.html) · [CSV de diferencias pareadas](../../outputs/evaluacion/101bc12e53fa/comparacion_pareada.csv). Ambos mosaicos tienen exactamente la misma grilla EPSG:32719 y **232.199.617 píxeles válidos**. El mosaico de 756 px marca 2,38 % de esos píxeles, frente a 2,57 % con 1008 px; la fracción de área detectada por sí sola no mide calidad.

| Métrica en bloques de prueba, tolerancia 10 m | 1008 px | 756 px | Diferencia 756 − 1008 |
| --- | ---: | ---: | ---: |
| Eje GNSS evaluable | 57,13 km | 57,13 km | 0 |
| Cobertura GNSS | 26,1 % | 27,8 % | +1,7 pp (IC pareado 95 %: −1,2 a +4,3 pp) |
| Concordancia de longitud predicha | 29,9 % | 28,9 % | −1,0 pp (IC pareado 95 %: −3,9 a +2,1 pp) |
| Eje predicho | 50,48 km | 56,41 km | +5,93 km |
| Longitud predicha sin verificación GNSS | 35,40 km | 40,14 km | +4,74 km |
| Huecos GNSS ≥10 m | 267 | 268 | +1 |

El esqueleto del área completa contiene **475 componentes** con 1008 px y **583** con 756 px (misma vectorización a 2 m y mínimo aislado de 20 m). Eso indica mayor fragmentación geométrica de la salida pequeña, aunque la longitud de huecos GNSS en prueba cambia poco (41,96 frente a 40,97 km).

Los IC de las dos diferencias porcentuales incluyen cero. Por ello **no hay evidencia suficiente aquí para afirmar que 756 px mejora la calidad**, aunque su cobertura puntual sea mayor. El criterio exploratorio prefijado en ajuste (`f1_concordancia`) también favorece 1008 px (0,374 frente a 0,357). Dado que 756 px costó **2,56 veces** más tiempo de CPU y produjo más longitud no verificada, **mantener 1008 px** es la decisión práctica para la siguiente iteración, hasta contar con GT experto y quizá otras áreas de estudio. Esto no demuestra que 1008 px sea óptimo universal.

## Límites

- Se modificó el tamaño nominal del tile; el solape efectivo también cambió ligeramente por la distribución de ventanas y el modelo reescaló la entrada. La comparación identifica el efecto del **procedimiento completo** de teselado, no un efecto causal aislado de un solo número.
- La referencia GNSS puede omitir senderos: los kilómetros sin concordancia no son falsos positivos verificados.
- Solo se probaron dos tamaños en una imagen y un prompt. Un tile de 504 px generaría **1793 tiles válidos** con el mismo solape solicitado y no se ejecutó en este experimento.
