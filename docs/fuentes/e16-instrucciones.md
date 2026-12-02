# Preparación de validación local

Copiar las plantillas a una carpeta de trabajo nueva. Las capas ejes_revisados y zonas_revisadas están vacías; zona_objetivo es sólo una guía de extensión. No trasladar automáticamente el GT OSM+GNSS a estas capas.

Anotar y revisar clases, visibilidad, fondo y ambigüedades con independencia de las predicciones. Declarar en el acta autoría, fecha, alcance, tolerancia y candidatos congelados. Después de revisar y guardar, calcular el SHA-256 del archivo anotado y asociarlo al acta. El hash identifica la versión revisada; no certifica su validez. No modificar auditorías sólo para evitar un fallo.

El controlador exige zonas revisadas que cubran la reserva y ejes revisados no vacíos en EPSG:32719. Sus declaraciones de independencia y exhaustividad requieren juicio del revisor. La validez de una geometría no demuestra que represente un camino real.

Ejecutar optimization_final_validation.py con --campaign, --annotation y --review únicamente después de completar la revisión. El comando sin esas entradas se detiene antes de puntuar reserva. Tras consultar los resultados no reajustar los parámetros con ellos.
