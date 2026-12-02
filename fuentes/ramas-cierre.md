# Ramas condicionales E08 a E11

## Materiales y alcance de verificación

El raster usado es C16_17_box-test.tif, identificado por SHA-256 en snapshot.json. Se comprueban celdas de archivo de 0,5 × 0,5 m y CRS EPSG:32719; esto no demuestra resolución de adquisición, resolución efectiva ni exactitud posicional. Los PNG usan provisionalmente bandas 1/2/3 y contraste global p2–p98, documentados en metadata.json; el orden RGB no está confirmado por procedencia específica.

El estado de conocimiento de AGENTS.md registra índices MS del proveedor declarados a 2 m, sin vínculo documentado con el mosaico. Este cierre no verifica esos índices como mediciones del mosaico ni de previsualizaciones, ni afirma pansharpening. E08 requiere metadatos de producción y correspondencia de bandas/productos antes de diseñar un cambio radiométrico interpretable.

## Decisiones

| Etapa | Estado | Motivo |
| --- | --- | --- |
| E08 | pendiente_evidencia | Procedencia y orden de bandas no confirmados; índices MS y mosaico sin vínculo documentado |
| E09 | no_activado | Regla de diagnóstico de bordes registrada antes del análisis |
| E10 | no_activado | Misma evidencia de borde que E09; cualquier grilla debe revalidar huellas |
| E11 | no_activado | No hay muestra revisada que atribuya errores a falta de contexto. Prueba histórica 756 px sin mejora concluyente pertenece a otro protocolo |


## Evidencia y límites del diagnóstico de bordes

Se registró antes del análisis activar ensayos de teselado si al menos 10 % de la omisión quedaba cerca de borde y la cobertura cercana era al menos 10 pp menor. La cercanía usa la mayor profundidad disponible entre todos los tiles que cubren cada muestra, con umbral 32 m de coordenadas métricas.

El grupo cercano contiene 33 muestras y 65.88 m de referencia; el interior contiene 46.526 km. No hubo omisión en el grupo cercano, por lo que no se activó E09/E10 con esta regla. El tamaño y composición del grupo limitan la inferencia: no demuestra ausencia universal de efectos de borde. Otra grilla exige volver a verificar separación de huellas y cobertura completa.

E11 no se activa por ahora: no existe una muestra revisada que atribuya errores a falta de contexto. El ensayo histórico de 756 px no tuvo mejora concluyente y pertenece a otro protocolo; no se trasladan sus porcentajes a esta campaña. Estas ramas siguen documentadas y reabribles; no se presentan como experimentos ejecutados.
