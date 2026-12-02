# Implementación de la campaña SAM en zona_eval

Primera entrega del plan PRY-04, del 26 de noviembre de 2026. `run_optimization.py` implementa congelación de insumos, auditoría automática, reproducción histórica y exportación de discrepancias para revisión. La selección de nuevos parámetros y la reserva de evaluación aún no se ejecutan.

Desde la raíz del proyecto, con el entorno existente:

```bash
python/.venv/bin/python python/run_optimization.py
python/.venv/bin/python python/run_optimization.py --stage status
python/.venv/bin/python python/run_optimization.py --stage verify
```

La campaña predeterminada es `zona_eval_20261126_v1`. Para otra instantánea usar `--campaign NOMBRE`. Las etapas individuales son `freeze`, `audit`, `baseline` y `diagnose`, respetando sus dependencias. `all`, predeterminado, las ejecuta en ese orden. No se vuelve a inferir SAM.

## Archivos y estados

- `snapshot/`: copias independientes de raster, zona, GT, dominio, manifiestos, los 130 PNG, máscaras base por tile y mosaico, resultados históricos y código/configuraciones. También contiene las versiones de paquetes instalados.
- `snapshot.json`: SHA-256, tamaño y ruta de cada archivo congelado. Los pesos del modelo no se copian; su revisión queda registrada y no se requieren para recalcular métricas.
- `estado.json`: estado, ejecutor empleado, productos y hashes por etapa automática. La auditoría automática no equivale a completar toda E01.
- `ejecutores/`: versiones del ejecutor que realizaron etapas después de la congelación. Se identifican por SHA-256 y no alteran el código archivado.
- `historial.jsonl`: eventos e intentos de ejecución desde la versión que incorpora este registro. Los estados iniciales anteriores se conservan en `estado.json` y sus ejecutores; no se reconstruyen eventos inexistentes.
- `E01/auditoria.json`: geometría, CRS, equivalencia de GT, selección de tiles, alineación de máscaras y pendientes de revisión.
- `E02/evaluacion/`: informe HTML, protocolo, tablas y esqueleto de la base recalculada desde las copias.
- `E02/reproduccion.json`: diferencias frente al histórico y tiempo de evaluación. No es tiempo de inferencia.
- `E02_diagnostico/diagnostico.gpkg`: capas de puntos `referencia` y `prediccion`, con distancia al conjunto opuesto, peso lineal, partición histórica y categoría automática.
- `E02_diagnostico/casos_revision.csv`: 80 ubicaciones diagnósticas con campos de revisión vacíos. No es una muestra probabilística para estimar precisión.

Las etapas completadas verifican sus productos antes de reutilizarlos. Las siguientes verifican la instantánea. Ante corrupción se detiene la ejecución; no se regenera silenciosamente el archivo. Una etapa fallida puede reanudarse tras corregir la causa; sus productos parciales no se consideran completos. Una nueva versión de datos exige otra campaña, no editar las copias.

El bloqueo `.lock` evita dos escritores simultáneos. Si el sistema interrumpe el proceso sin permitir limpieza, comprobar el PID del bloqueo y que no siga ejecutándose antes de retirarlo. No iniciar otra escritura sobre la campaña activa.

## Evidencia obtenida

La campaña inicial verificó 130 tiles y un GT de 512 geometrías / 68,184 km. El polígono original es EPSG:4326 y se transforma en memoria a EPSG:32719. Su superficie geométrica es aproximadamente 17,89 km²; no debe confundirse con el área de píxeles válidos o el área sumada de tiles solapados.

Se reprodujeron exactamente cobertura, concordancia y F1 de concordancia tanto en ajuste como en prueba. Las diferencias fueron 0 pp. En prueba: cobertura 29,46 %, concordancia 70,09 % y F1 de concordancia 41,49 %. Son resultados exploratorios respecto de una referencia auxiliar, no precisión verificada.

El diagnóstico de todo el dominio reúne 34.350 muestras GT y 11.453 centros de esqueleto predicho. A 10 m, aproximadamente 38,04 km GT no tienen correspondencia y 9,23 km predichos quedan sin verificar. Estos totales incluyen ajuste y prueba; no compararlos directamente con los porcentajes de prueba sola. Los puntos no son réplicas estadísticas independientes ni representan igual longitud en ambos conjuntos.

## Trabajo siguiente

1. Revisar los casos sobre Pléiades y adjudicar causas; el algoritmo no puede determinar visibilidad ni verdad de terreno por distancia al GT.
2. Confirmar RGB con metadatos del proveedor; el raster declara bandas sin interpretación RGB formal.
3. Preparar subzonas y anotación independiente dentro de zona_eval, con separación de huellas de tiles.
4. Implementar modo de desarrollo que no lea ni reporte la reserva.
5. Ejecutar E03–E05 con configuraciones cerradas y registrar decisiones.

No se crean particiones supuestamente independientes ni se promueven variantes automáticamente con el GT auxiliar. Estas tareas requieren el diseño de E01, además del código de inferencia existente.

## Verificación del código

```bash
python/.venv/bin/python -m unittest discover -s python -p 'test_*.py'
```

Las pruebas nuevas comprueban independencia de copias, detección de corrupción, bloqueo concurrente y reanudación después de fallo. Se complementan con las pruebas geométricas del evaluador y la reproducción real de la campaña.
