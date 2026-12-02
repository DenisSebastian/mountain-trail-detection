# E12 Fusión de tiles

## Pregunta y método

¿Mejora cambiar la unión de máscaras solapadas? Se compararon OR, prioridad al centro válido más cercano y mayoría estricta de tiles válidos. Los empates de centro se resuelven por nombre y los de mayoría como ausencia. Se utilizan exactamente los mismos 84 tiles y máscaras trails 0,20/0,50; no se infiere ni se usa GT para construir las fusiones.

## Resultados

| Variante | Cobertura | Concordancia | F1 exploratorio | Sin verificar km |
| --- | --- | --- | --- | --- |
| OR | 47.21 % | 89.18 % | 61.74 % | 1.558 |
| centro | 45.14 % | 92.06 % | 60.58 % | 1.036 |
| mayoria | 42.74 % | 93.38 % | 58.64 % | 0.792 |


## Decisión

Se mantiene OR. Las alternativas reducen recuperación y ninguna cumple el margen práctico. El mosaico OR reconstruido coincide píxel a píxel con el control nativo y no hay píxeles de desarrollo sin cobertura de tiles. Las nuevas fusiones y sus controles permanecen disponibles para inspección.

## Alcance

Los resultados se refieren al dominio de desarrollo y al GT auxiliar OSM+GNSS. La referencia no es exhaustiva ni una validación independiente de terreno. Concordancia no equivale a precisión real; longitud sin verificar no equivale a falsos positivos. La reserva no se evaluó.

Las tolerancias y población de referencia permanecen fijas. Los intervalos pareados usan bloques de 500 m, 1000 remuestreos y semilla 42; son exploratorios, sin corrección por comparaciones múltiples ni incertidumbre del GT. El criterio operativo de preselección requiere +3 pp de recuperación y pérdida de concordancia no mayor a 2 pp; no sustituye la revisión científica.
