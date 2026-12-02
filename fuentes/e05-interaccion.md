# E05 Interacción entre confianza y máscara

Campaña `zona_eval_20261126_v1`, 27 de noviembre de 2026. Se comparan nueve configuraciones de trails en los mismos 84 tiles de desarrollo, con referencia auxiliar OSM+GNSS. La reserva propuesta queda fuera de la inferencia y de las métricas.

| Confianza | Máscara 0,30 | Máscara 0,50 | Máscara 0,70 |
|---|---|---|---|
| 0,10 | Nueva | Nueva | Nueva |
| 0,20 | Reutilizada E04 | Reutilizada E03 validado | Reutilizada E04 |
| 0,35 | Nueva | Nueva | Nueva |

La base es confianza 0,20 y máscara 0,50. Modelo, imagen, contraste, teselado y posprocesamiento se conservan: CPU float32, 8 hilos; unión OR; ejes 2 m, cierre 1 px y mínimo aislado 20 m; tolerancia principal 10 m. La comparación no modifica pesos.

## Ejecución eficiente y controles de equivalencia

**Estado:** ejecutado y evaluado. Se mantiene trails, confianza **0,20** y máscara **0,50**. Ninguna configuración nueva supera la base ni cumple el margen práctico de recuperación/concordancia del plan. La decisión está en `E05_decision_v1/`.

| Confianza | Máscara | Cobertura | Concordancia | F1 exploratorio |
|---|---|---:|---:|---:|
| 0,10 | 0,30 | 41,88 % | 19,64 % | 26,74 % |
| 0,10 | 0,50 | 53,85 % | 17,85 % | 26,81 % |
| 0,10 | 0,70 | 49,78 % | 55,02 % | 52,27 % |
| 0,20 | 0,30 | 48,31 % | 37,96 % | 42,51 % |
| **0,20** | **0,50** | **47,21 %** | **89,18 %** | **61,74 %** |
| 0,20 | 0,70 | 45,58 % | 92,70 % | 61,11 % |
| 0,35 | 0,30 | 39,16 % | 92,77 % | 55,07 % |
| 0,35 | 0,50 | 38,64 % | 96,21 % | 55,13 % |
| 0,35 | 0,70 | 38,40 % | 97,38 % | 55,08 % |

Las seis variantes nuevas tienen IC pareados de diferencia de F1 por debajo de cero, condicionados al procedimiento exploratorio. Para 0,35/0,50, el cambio es −6,61 pp, IC [−12,20; −2,24]; para 0,10/0,70 es −9,47 pp, IC [−15,38; −3,84]. La alternativa 0,20/0,70 reutilizada de E04 permanece próxima y su diferencia de F1 incluye cero.

Hay interacción: el contraste de F1 para 0,10/0,70 es +26,09 pp, IC [17,35; 34,09]. Es una diferencia de diferencias; no significa ganar a la base. Reducir confianza resulta menos desfavorable con máscara 0,70 que con 0,50. Para 0,35/0,70 el contraste es +0,57 pp, IC [−0,81; +2,32], inconcluso.

El mejor resultado observado es interior a la grilla; no se amplía el rango. El anidamiento raster se verifica, pero no implica cobertura lineal monótona después de esqueletizar: con confianza 0,10, máscara 0,30 recupera menos eje que máscara 0,50. E06 estudiará la conversión a ejes con las máscaras fijas.

Se verificaron **252 máscaras idénticas a E04** y el anidamiento en ambos factores para los 84 tiles. El caché ocupa aproximadamente 142,5 MB y el contador de forward/caché de esta ejecución fue 271,51 s. No es un benchmark medido de seis inferencias independientes ni incluye todas las tareas posteriores.

El modelo calcula una sola salida cruda para cada tile y el concepto trails. El posprocesador oficial aplica los nueve pares de umbrales a esa salida. Las seis variantes nuevas se exportan como máscaras independientes; las tres de confianza 0,20 se usan para verificar equivalencia píxel a píxel con E04 y se reutilizan en la tabla final.

El caché `.npz` conserva logits de instancias, logits de máscaras, cajas, logits de presencia y tamaño de destino, en float32 y sin pickle. Se retienen únicamente las queries cuyo score combinado supera 0,10; ninguna configuración de este diseño puede aceptar las descartadas. No se aplica cuantización. Para probar confianza menor a 0,10 se necesita una nueva salida cruda: el caché compacto no permite recuperarla.

Las pruebas sintéticas comparan máscaras, cajas y scores entre posprocesamiento directo y caché para los nueve pares, incluyendo presencia opcional. El control real compara tres máscaras por tile con las corridas previas: 252 comparaciones al completar el lote. Además verifica anidamiento en confianza y en máscara antes de esqueletizar.

## Comandos

```bash
python/.venv/bin/python python/run_optimization_interaction.py --campaign outputs/optimizacion/zona_eval_20261126_v1
python/.venv/bin/python python/summarize_optimization_interaction.py --campaign outputs/optimizacion/zona_eval_20261126_v1
```

El ejecutor usa bloqueo exclusivo, estados y hashes de dependencias. Cada tile publica su caché, máscaras y registro verificable; se pueden reutilizar tiles terminados después de una interrupción. Los resultados históricos no se sobrescriben. Las seis configuraciones TOML quedan en `E05_interaccion_v1/configs/`; el ejecutor compartido es la ejecución eficiente de esa grilla, no seis forwards independientes.

## Productos

- `E05_interaccion_v1/estado.json`: diseño, hashes, progreso y estado final.
- `codigo/`: ejecutor, evaluador y código del posprocesador usado.
- `cache/` y `tiles/`: arrays crudos retenidos, controles y trazabilidad por tile.
- `variantes/cXXX_mYYY/inferencia/`: máscaras, detecciones, mosaico y run.json de cada variante nueva.
- `evaluacion/cXXX_mYYY/`: recorte nativo, eje, métricas y curvas de cada variante nueva. Se reutilizan los paquetes de evaluación 0,20 ya verificados.
- `comparacion.csv` y `comparacion.json`: nueve variantes con diferencias frente a 0,20/0,50.
- `controles.json`: equivalencia con E04 y anidamiento de ambas familias.
- `E05_analisis_v1/comparacion_pareada.json`: cambios de cobertura, concordancia y F1 con IC espaciales pareados.
- `E05_analisis_v1/interacciones.json`: diferencias de diferencias e intervalos, para separar efectos condicionales de ambos factores.
- `E05_analisis_v1/*_bloques.csv`: contribuciones por bloque para reproducir los cálculos.

Los tiempos del forward y caché son compartidos; `elapsed_seconds` queda vacío por variante para evitar atribuirles tiempos independientes inexistentes. El contador de cada tile incluye su posprocesamiento y exportación; el contador agregado de forward/caché no incluye esa parte. No se compara este costo con seis inferencias independientes no medidas.

## Evaluación de la interacción

Para c = 0,10 o 0,35 y m = 0,30 o 0,70, el contraste es:

`[M(c,m) − M(0,20,m)] − [M(c,0,50) − M(0,20,0,50)]`

M representa cobertura, concordancia o F1. Un contraste no nulo indica que el efecto de cambiar confianza depende del umbral de máscara, en esa métrica y dominio. El bootstrap remuestrea los mismos bloques de 500 m para las cuatro configuraciones: 1000 repeticiones, semilla 42 e IC 95 %. Son resultados exploratorios; no representan pruebas confirmatorias independientes ni incorporan error del GT o corrección por comparaciones múltiples.

## Regla de decisión

La preselección auxiliar busca al menos +3 pp de cobertura y pérdida de concordancia no mayor a 2 pp respecto de 0,20/0,50. Se reportan siempre F1, huecos, longitud sin verificar e intervalos pareados. El mayor F1 por sí solo no obliga a sustituir la base. La promoción científica requiere referencia y conexiones revisadas; E01 mantiene esas tareas pendientes.

Si el mejor candidato queda en el borde de la grilla, se informa que el óptimo no está localizado; cualquier ampliación requiere una versión registrada antes de ejecutarse. La grilla actual no se amplía silenciosamente.
