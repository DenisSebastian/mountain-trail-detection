---
tipo: actividad
fecha: 2026-11-16
estado: hecho
relacionado: [GT-A, TF-03, INS-02]
tags: [actividad, ground-truth, gnss, esqueleto, linestring]
---

# ACT-2026-11-16 · Eje del haz GNSS a `LineString`

↑ [[00 Maestro - Acceso Montaña]] · Relacionado: [[GT-A Fusión raster OSM + GNSS]] · [[TF-03 Polígonos de ruta a LineString]] · Continúa: [[ACT-2026-11-16 Filtro GNSS para ground truth]]

## Objetivo
Convertir el haz ancho de trazas GNSS filtradas en líneas únicas (eje), primer `LineString` candidato a GT «plata».

## Qué se hizo
Script `python/gt_gnss_centerline.py` (entrada: los raster de `gt_gnss_filter.py`):
1. **Núcleo del haz:** celdas con ≥ 3 atletas cuya densidad suavizada (σ = 3 m) es ≥ 40 % del máximo local en una ventana de 30 m. El eje sigue la cresta de uso, no el centro geométrico de la mancha.
2. Cierre morfológico, eliminación de manchas pequeñas y **esqueleto** de 1 píxel (`skimage`).
3. Vectorización: segmentos entre píxeles vecinos → unión en líneas entre cruces (`shapely`).
4. **Poda:** ramas terminales < 25 m y líneas aisladas < 150 m.
5. **Unión de extremos sueltos:** con la línea más cercana a ≤ 40 m, dentro de ±60° de la dirección de avance y solo si el puente pasa por celdas con trazas.
6. Suavizado (media móvil de 3 vértices), simplificación a 1 m y atributos por línea.

```bash
uv pip install --python python/.venv/bin/python -r python/requirements-gt.txt
python/.venv/bin/python python/gt_gnss_centerline.py
```

Tarda ~15 s. Dependencias nuevas en `python/requirements-gt.txt`: `scipy`, `scikit-image`, `shapely`.

## Resultados (box-test)

| Métrica | Valor |
| --- | --- |
| Líneas | 938 |
| Largo total | 210,6 km |
| Cruces (nodos con ≥ 3 líneas) | 560 |
| Extremos sueltos antes / después de unir | 298 / 191 |
| Puentes agregados | 104 |

| Uso (mediana de atletas sobre la línea) | km |
| --- | --- |
| Mixta (pie y bici ≥ 3) | 144,7 |
| Bici | 42,7 |
| Pie | 18,7 |
| Conjunta (solo sumando clases) | 4,6 |

![Ejes (rojo) sobre densidad de atletas, zona de mayor uso, 1,6 × 1,6 km](../../outputs/gt_gnss/ejes_detalle.png)

## Observaciones de la inspección visual
- En haces simples el eje sigue bien el centro de la densidad, incluidas las curvas cerradas.
- En zonas de **haces muy anchos o superpuestos** (parte baja de la zona de mayor uso) salen varias líneas paralelas y cruces cortos: no se sabe sin la imagen si son rutas distintas o artefactos.
- Quedan fragmentos sueltos en rutas de poco uso, donde el mínimo de 3 atletas corta la traza.
- 191 extremos sueltos: parte son finales reales de ruta o el borde del área; no se ha separado cuántos.

## Salidas (`outputs/gt_gnss/`)

| Archivo | Contenido |
| --- | --- |
| `gnss_ejes.shp` | `LineString` con `id`, `largo_m`, `uso`, `n_atletas`, `n_pie`, `n_bici` (medianas a lo largo de la línea) |
| `ejes.png`, `ejes_detalle.png` | Vista general y detalle |
| `resumen_ejes.json` | Parámetros y conteos |

## Límites
- **Sin comparar con Pléiades ni OSM.** No se ha medido el desplazamiento del eje respecto a la huella visible.
- Los parámetros (40 %, 30 m, 25 m, 150 m, 40 m) son valores iniciales razonables, no calibrados.
- El 69 % del largo es de uso mixto: la separación pie/bici distingue poco en esta zona.

## Siguientes pasos
- Revisar `gnss_ejes.shp` en QGIS sobre Pléiades y OSM.
- Conseguir extracto OSM y hacer la fusión por clases de evidencia → [[INS-04 Rutas OpenStreetMap]].
- Reutilizar pasos 2–6 sobre `paths_mosaic.tif` de SAM 3 → [[TF-03 Polígonos de ruta a LineString]].
