# E06 Resolución de extracción de ejes

Campaña `zona_eval_20261126_v1`, 27 de noviembre de 2026. Se mantuvieron las máscaras nativas de paths y trails con confianza 0,20 y máscara 0,50, y se comparó vectorización a 0,5 / 1 / 2 m. No se volvió a ejecutar SAM. Se desactivaron cierre y filtro de componentes para aislar la resolución de representación del eje.

**Decisión:** mantener **2 m** para estudiar la limpieza en E07. Ninguna resolución fina aporta la mejora práctica de recuperación prevista. Los resultados siguen siendo exploratorios contra OSM+GNSS y la reserva no se evaluó.

## Resultados sin cierre ni filtro

| Prompt | Resolución | Cobertura | Concordancia | F1 exploratorio | Tiempo | Memoria pico |
|---|---:|---:|---:|---:|---:|---:|
| paths | 0,5 m | 49,58 % | 54,26 % | 51,81 % | 4,96 s | 1524 MiB |
| paths | 1 m | 49,31 % | 56,76 % | 52,78 % | 1,80 s | 565 MiB |
| paths | 2 m | 49,22 % | 58,80 % | 53,58 % | 0,92 s | 279 MiB |
| trails | 0,5 m | 47,81 % | 86,81 % | 61,66 % | 5,39 s | 1521 MiB |
| trails | 1 m | 47,72 % | 87,22 % | 61,69 % | 1,83 s | 563 MiB |
| trails | **2 m** | **47,66 %** | **87,73 %** | **61,77 %** | **0,92 s** | **281 MiB** |

En trails, 0,5 m aporta +0,15 pp de cobertura frente a 2 m, muy por debajo del margen práctico de +3 pp, y −0,92 pp de concordancia. El cambio de F1 es −0,11 pp, IC pareado 95 % [−0,43; +0,13]. A 1 m, el cambio de F1 es −0,08 pp, IC [−0,27; +0,09]. Ninguna de las diferencias de F1 en trails es concluyente bajo el bootstrap aplicado.

En paths, las diferencias de F1 son −1,77 pp para 0,5 m, IC [−2,68; −0,80], y −0,81 pp para 1 m, IC [−1,35; −0,32]. Estas comparaciones corresponden a la conversión sin limpieza de cada prompt; no son contrastes contra otro modelo o territorio.

El número de componentes de 8 vecinos en trails fue 129 / 109 / 89 a 0,5 / 1 / 2 m; en paths, 396 / 345 / 258. Son componentes del esqueleto raster, no una validación topológica ni una prueba de conectividad correcta.

## Referencia y dominio comunes

El GT se muestrea una sola regla fija: grilla de validez 2 m, paso 2 m y tolerancia principal 10 m. Las seis ejecuciones reproducen las mismas **23.448 muestras y 46,592325 km** de referencia; su hash de coordenadas, pesos e IDs coincide.

La grilla predicha cambia con la resolución del eje. Se intersecta su validez nativa con el soporte común de referencia, por centro de píxel, antes de esqueletizar. El conjunto de muestras GT no cambia al pasar de 2 m a 0,5 m. La superficie discretizada de las grillas predichas puede variar ligeramente en los bordes; se registran los píxeles admitidos antes y después del control para cada variante.

Las máscaras ya están recortadas en resolución nativa a desarrollo. Las distancias se calculan sólo con puntos admitidos, sin cargar GT de reserva. Se conservan tolerancias 5/10/15/20/30 m y el mismo bootstrap espacial: bloques de 500 m, 1000 remuestreos y semilla 42. Los intervalos son exploratorios, sin corrección múltiple ni incertidumbre de anotación.

El paso GT sigue siendo 2 m incluso al representar el eje a 0,5 m. Por tanto, una grilla fina no demuestra exactitud submétrica de la referencia o del producto.

## Separación del efecto de limpieza

La configuración histórica de trails a 2 m, cierre 1 px y mínimo aislado 20 m tiene F1 61,74 %, cobertura 47,21 % y concordancia 89,18 %. E06 sin limpieza a 2 m tiene F1 61,77 %. Esa diferencia no se atribuye a resolución: ambos usan 2 m y cambia la limpieza.

Los controles históricos se guardan aparte en `controles_historicos_con_limpieza.json`. Las diferencias pareadas principales usan **2 m sin cierre ni filtro dentro de cada prompt**. La eventual elección de limpieza corresponde a E07; este resultado no reemplaza automáticamente el posprocesamiento histórico por una variante sin limpieza.

## Tiempo y memoria

Cada variante se ejecutó una vez en un proceso nuevo. El tiempo incluye lectura de grillas, extracción, evaluación, bootstrap y diagnóstico de componentes; no incluye imports, arranque del proceso, inferencia SAM o preparación del paquete. El ejecutor registra también el tiempo externo del proceso completo.

La memoria pico se obtiene de `ru_maxrss` y se convierte a MiB (1024² bytes en macOS; conversión correspondiente en Linux); incluye imports y toda la evaluación del proceso. El nombre del campo es `memoria_pico_mb`, pero la unidad reportada es MiB. No se trata de incremento neto respecto de una línea base de memoria.

En esta medición de trails, 0,5 m usó aproximadamente 5,9 veces el tiempo y 5,4 veces la memoria de 2 m. Son mediciones descriptivas únicas, sujetas a carga y caché del equipo, no un benchmark universal.

## Reproducción y trazabilidad

```bash
python/.venv/bin/python python/run_optimization_resolution.py --campaign outputs/optimizacion/zona_eval_20261126_v1
python/.venv/bin/python -m unittest discover -s python -p 'test_*.py'
```

El primer comando valida y reutiliza resultados completos; no los sobrescribe. Cada variante conserva configuración, eje GeoTIFF, curvas, contribuciones por bloque y resumen. Se guardan código, hashes, estados y logs en `E06_resolucion_v1/`.

Productos principales: `comparacion.csv/json`, `comparacion_pareada.json`, `evaluacion/<prompt>_rXXX/eje.tif`, `plan.json`, `controles_historicos_con_limpieza.json` y `estado.json`. La decisión se conserva en `E06_decision_v1/`.

Las pruebas específicas verifican exclusión de subpíxeles fuera del soporte común y conservación exacta de muestras GT a las tres resoluciones. E01 mantiene pendiente la revisión experta de clases, visibilidad y referencia.
