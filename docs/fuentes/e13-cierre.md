# E13 Reconexión geométrica

## Diseño

Se compararon distancias máximas 5/10/20 m y ángulos máximos 20/40 grados. Sólo se consideran extremos de componentes distintas, alineados y con soporte en al menos 80 % de las celdas muestreadas de la línea. El soporte deriva de trails 0,10/0,70; no del GT. Se rechazan cruces, contacto con otras ramas, ciclos nuevos y reutilización de un extremo.

## Resultados

| Variante | Enlaces propuestos | Cobertura | F1 exploratorio |
| --- | --- | --- | --- |
| d5_a20 | 0 | 47.21 % | 61.74 % |
| d5_a40 | 0 | 47.21 % | 61.74 % |
| d10_a20 | 0 | 47.21 % | 61.74 % |
| d10_a40 | 0 | 47.21 % | 61.74 % |
| d20_a20 | 0 | 47.21 % | 61.74 % |
| d20_a40 | 0 | 47.21 % | 61.74 % |


Las seis configuraciones evaluaron 54 casos de pares, correspondientes a 20 pares únicos de coordenadas. Los recuentos agregados de rechazo incluyen repeticiones entre configuraciones. No pasó ningún enlace los controles; no se relajaron umbrales después de observar el resultado.

## Decisión y revisión

Se mantiene la red sin reconexión. El código y las capas de candidatos/rechazos permiten inspeccionar por qué falla cada par. La ausencia de enlaces aceptados no prueba que no existan cortes reales: el alcance máximo, el soporte y los criterios conservadores pueden excluirlos. El análisis no valida seguridad, transitabilidad o conexiones reales. Cualquier futura aceptación necesita revisión independiente de conexiones falsas.
