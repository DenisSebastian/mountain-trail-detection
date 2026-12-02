# Reproducción y registro

## Producto reproducible

La entrega de desarrollo conserva red, máscaras seleccionadas, dominio, referencia auxiliar, código y un reproductor que recalcula métricas y exportación desde copias relativas. Se prueban igualdad de métricas y conservación del grafo antes de publicar el paquete.

## Registros

- Cada experimento conserva configuración, hashes, resultados y decisión. Los snapshots previos permanecen intactos.
- cierre_v1 contiene código de la ejecución E07–E15, plan registrado, resultados por variante y controles.
- informes_v2 contiene este índice, informes HTML/Markdown y el diseño completo de ablaciones.
- entrega_desarrollo_v2 contiene reproducción portátil de posprocesamiento, red, archivo snapshot original e inventario SHA-256.
- E16 sólo puede ejecutarse con anotación y acta aportadas; no se incluye validación final inexistente.

## Comandos

python/.venv/bin/python python/optimization_finish.py --campaign outputs/optimizacion/zona_eval_20261126_v1

python/.venv/bin/python python/optimization_reports.py --campaign outputs/optimizacion/zona_eval_20261126_v1

python/.venv/bin/python python/package_optimization.py --campaign outputs/optimizacion/zona_eval_20261126_v1

En la entrega: ejecutar reproducir.py con un Python que tenga las dependencias registradas. El reproductor no descarga modelos ni reejecuta SAM; la reproducción de inferencia requiere el checkpoint fijado y las condiciones de preparación de imágenes conservadas en los registros originales.

## Alcance documental

Estos informes son una base para integración editorial en el libro. No se alteraron capítulos, figuras o auditorías del libro existente. Los hechos nuevos, hipótesis, declaraciones y pendientes están separados; una auditoría de hashes acredita integridad de archivo, no validez científica.
