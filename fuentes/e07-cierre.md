# E07 Limpieza de ejes

## Pregunta y diseño

¿Cambian recuperación y continuidad al aplicar cierre o eliminar componentes pequeños? Se compararon doce variantes: paths/trails × cierre 0/1 × mínimos aislados 0/20/50 m, a grilla de ejes 2 m. Las máscaras de entrada son fijas, con confianza 0,20 y máscara 0,50. No se ejecutó SAM.

El cierre de una iteración utiliza la cruz de conectividad del código en la grilla de 2 m; no garantiza reparar un hueco de una longitud máxima fija. El filtro vigente usa longitud aproximada de componente (píxeles × 2 m); no poda ramas dentro de una componente grande.

## Resultados

| Variante | Cobertura | Concordancia | F1 exploratorio | Sin verificar km |
| --- | --- | --- | --- | --- |
| paths_c0_min0 | 49.22 % | 58.80 % | 53.58 % | 9.574 |
| paths_c0_min20 | 48.48 % | 60.57 % | 53.86 % | 8.824 |
| paths_c0_min50 | 47.69 % | 62.48 % | 54.09 % | 7.979 |
| paths_c1_min0 | 49.05 % | 60.71 % | 54.26 % | 8.710 |
| paths_c1_min20 | 48.32 % | 62.45 % | 54.49 % | 8.031 |
| paths_c1_min50 | 47.52 % | 63.98 % | 54.54 % | 7.372 |
| trails_c0_min0 | 47.66 % | 87.73 % | 61.77 % | 1.809 |
| trails_c0_min20 | 47.23 % | 89.16 % | 61.75 % | 1.568 |
| trails_c0_min50 | 46.06 % | 89.34 % | 60.78 % | 1.497 |
| trails_c1_min0 | 47.64 % | 87.96 % | 61.80 % | 1.762 |
| trails_c1_min20 | 47.21 % | 89.18 % | 61.74 % | 1.558 |
| trails_c1_min50 | 46.04 % | 89.88 % | 60.89 % | 1.407 |


## Decisión y controles

Se mantienen paths_c1_min20 y trails_c1_min20. Ninguna alternativa supera el margen práctico frente al control propio. Los controles cierre 1 / mínimo 20 reproducen exactamente cobertura, concordancia y F1 históricos.

Las diferencias pareadas de las diez comparaciones contra control quedan en cierre_v1/E07/pareadas.json. Cada variante conserva eje, curvas, contribuciones por bloque, configuración y hashes.

## Alcance

Los resultados se refieren al dominio de desarrollo y al GT auxiliar OSM+GNSS. La referencia no es exhaustiva ni una validación independiente de terreno. Concordancia no equivale a precisión real; longitud sin verificar no equivale a falsos positivos. La reserva no se evaluó.

Las tolerancias y población de referencia permanecen fijas. Los intervalos pareados usan bloques de 500 m, 1000 remuestreos y semilla 42; son exploratorios, sin corrección por comparaciones múltiples ni incertidumbre del GT. El criterio operativo de preselección requiere +3 pp de recuperación y pérdida de concordancia no mayor a 2 pp; no sustituye la revisión científica.
