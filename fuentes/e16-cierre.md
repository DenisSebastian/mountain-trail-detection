# E16 Validación local pendiente

## Estado

No se calculan métricas de la reserva con OSM+GNSS para simular una validación final. Hace falta anotación revisada, clases y fondo comprobados en las subzonas, y un acta que identifique revisor, fecha, archivo, alcance e incertidumbre. La imagen y resultados globales fueron explorados previamente: incluso con nueva anotación, la conclusión será validación local, no generalización a otra montaña.

## Implementación preparada

optimization_final_validation.py exige archivo GPKG con zonas_revisadas y ejes_revisados en EPSG:32719. Verifica geometrías, cobertura de la reserva propuesta, hashes y acta de candidatos congelados. Sólo después prepara el dominio, infiere los 36 tiles de reserva y compara paths/trails sin reajuste. Está implementada la configuración cerrada OR, sin reconexión; un cambio de candidato exige actualizar su reproducción antes de validar.

La independencia, exhaustividad y validez científica se declaran por el revisor y no pueden certificarse automáticamente. Las comprobaciones geométricas no las sustituyen. El comando sin anotación ni acta se rechaza antes de cargar o puntuar referencia de reserva.

## Evidencia necesaria

- Metadatos del proveedor que vinculen bandas y productos con el mosaico usado.
- Anotación independiente de ejes visibles y zonas completamente revisadas, con clases y ambigüedad.
- Revisión de representatividad, separación de huellas y temporalidad.
- Justificación independiente de la tolerancia de 10 m y acta del conjunto de candidatos.

Las plantillas vacías se entregan en E16_preparacion_v2. No se marcan como revisadas por generarlas. Su capa guía usa MultiPolygon, igual que la geometría fuente de subzonas; la corrección de formato queda versionada y no cambia la evidencia científica.
