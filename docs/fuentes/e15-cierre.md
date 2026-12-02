# E15 Ablaciones y cierre de candidatos

## Diseño

Se descomponen cambios de inferencia, conversión y fusión frente a paths con conversión histórica. Se reutilizan resultados con idéntico GT, dominio, tolerancia y referencia; se verifica equivalencia de los ejes. No se vuelven a contar copias de la misma configuración como replicaciones independientes.

| Ablación | Equivalente a | Cobertura | Concordancia | F1 exploratorio |
| --- | --- | --- | --- | --- |
| base_original_paths |  | 48.32 % | 62.45 % | 54.49 % |
| solo_inferencia_trails |  | 47.21 % | 89.18 % | 61.74 % |
| solo_conversion_paths | base_original_paths | 48.32 % | 62.45 % | 54.49 % |
| inferencia_conversion | solo_inferencia_trails | 47.21 % | 89.18 % | 61.74 % |
| inferencia_conversion_fusion | solo_inferencia_trails | 47.21 % | 89.18 % | 61.74 % |


## Decisión

Quedan cerrados para la validación local el comparador paths y el candidato trails 0,20/0,50 con conversión histórica y fusión OR. Limpieza y fusión no se promueven como cambios; por eso varias ablaciones son equivalentes. La reconexión no forma parte del candidato final. El diseño completo v2 de esta tabla complementa el resumen inicial E15 conservado en cierre_v1.

La diferencia entre paths y trails pertenece a desarrollo sobre referencia auxiliar, sin afirmación de precisión real. Los candidatos se congelan antes de evaluar reserva y cualquier reajuste posterior debe abrir una campaña exploratoria nueva.
