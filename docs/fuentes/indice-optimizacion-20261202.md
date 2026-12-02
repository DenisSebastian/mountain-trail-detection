# Documentación de la optimización

Actualización del 2 de diciembre de 2026. Está cerrado el desarrollo automático verificable, con informes por etapa, dos redes vectoriales y una entrega reproducida desde copias. La campaña no se presenta como validación científica final: E01/E02 mantienen revisión experta, E08 requiere procedencia y E16 no se evaluó.

## Lectura principal

- [Síntesis e índice HTML](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/index.html).
- [Síntesis Markdown](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/index.md), base para integración editorial.
- [Registro de todas las etapas](experimentos.csv).
- [Plan de optimización](../PRY-04%20Plan%20de%20optimización%20SAM3%20en%20zona_eval.md).
- [Síntesis de configuración seleccionada, ventajas, límites y transferencia](SINT-01%20Configuración%20seleccionada%20y%20transferencia%20a%20escena%20general.md).

## Informes nuevos

- [E07 Limpieza](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E07.md): doce variantes, controles y diferencias pareadas.
- [E08–E11 Condicionales](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/condicionales.md): evidencia de materiales, denominadores de bordes y motivos de no ejecución.
- [E12 Fusión](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E12.md): OR, centro y mayoría.
- [E13 Reconexión](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E13.md): seis configuraciones; ningún enlace aceptado; candidatos y rechazos inspeccionables.
- [E14 Red vectorial](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E14.md): nodos, aristas, ciclos, procedencia y conservación de longitud.
- [E15 Ablaciones](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E15.md): diseño completo con equivalencias, sin contar duplicados como réplicas.
- [E16 Revisión pendiente](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/E16.md): controlador preparado, requisitos y alcance.
- [E17 Reproducción](../../../outputs/optimizacion/zona_eval_20261126_v1/informes_v2/reproducibilidad.md).

## Entrega

La versión vigente es [entrega_desarrollo_v2](../../../outputs/optimizacion/zona_eval_20261126_v1/entrega_desarrollo_v2/README.md). Incluye redes GeoPackage, máscaras seleccionadas, referencia auxiliar, dominio, código, informes, archivo snapshot original y reproductor. Se verificaron métricas y grafo desde copias relativas, sin ejecutar SAM.

Red principal: [trails](../../../outputs/optimizacion/zona_eval_20261126_v1/entrega_desarrollo_v2/redes/trails/red.gpkg). Comparador: [paths](../../../outputs/optimizacion/zona_eval_20261126_v1/entrega_desarrollo_v2/redes/paths/red.gpkg). La primera tiene 169 aristas, 198 nodos y 14,402 km; la segunda, 499 aristas, 532 nodos y 21,388 km. Son propuestas de imagen; no rutas de acceso o transitabilidad verificadas.

La versión 2 corrige la declaración MultiPolygon de una capa guía vacía de revisión, coherente con su fuente. No cambia datos experimentales, métricas o candidatos. La versión 1 se conserva y el motivo está en cambio_de_version.json. No se regeneraron snapshots ni auditorías científicas para ocultar cambios de evidencia.

## Estados del registro

Completado/evaluado acredita ejecución y documentación dentro del alcance declarado. Evaluado_diagnostico no promueve conexiones como verdaderas. Exportado_desarrollo y entregado_desarrollo describen productos de referencia auxiliar. No_activado describe una rama condicional con motivo, no un ensayo ejecutado. Pendiente_evidencia y preparado_pendiente_revision requieren información o juicio que no puede inventarse automáticamente.

Los informes HTML tienen navegación, tablas y CSS de impresión. Se verificaron enlaces y estructura; la inspección visual del navegador integrado no estuvo disponible. El libro existente no fue modificado ni renderizado en este cierre; estos documentos quedan como base para una integración posterior con sus auditorías obligatorias.
