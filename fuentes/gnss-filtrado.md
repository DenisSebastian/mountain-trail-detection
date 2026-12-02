---
tipo: actividad
fecha: 2026-11-16
estado: hecho
relacionado: [GT-A, INS-02]
tags: [actividad, ground-truth, gnss, filtro]
---

# ACT-2026-11-16 · Filtro GNSS para ground truth

↑ [[00 Maestro - Acceso Montaña]] · Relacionado: [[GT-A Fusión raster OSM + GNSS]] · [[INS-02 Trazas GNSS]]

## Objetivo
Implementar el paso GNSS de la opción A′: quitar las líneas rectas y quedarse con los recorridos frecuentes, en el box-test.

## Qué se hizo
Script `python/gt_gnss_filter.py`:
1. Selecciona actividades cuyo rectángulo toca el área (20.149).
2. Clasifica por tipo: **pie** (`Hike`, `Walk`, `Run`) y **bici** (`Ride`, `EBikeRide`); descarta el resto (70).
3. Une las partes de cada actividad en una secuencia y **corta donde dos vértices consecutivos distan más de 100 m**.
4. Descarta fragmentos de menos de 100 m y lo que cae fuera del área.
5. Rasteriza a 2 m y cuenta **atletas distintos** por celda (cada traza ensanchada 4 m), por clase y en total.
6. Marca como candidata la celda con ≥ 3 atletas.

```bash
python/.venv/bin/python python/gt_gnss_filter.py --overwrite
```

Parámetros: `--max-segment-pie`, `--max-segment-bici`, `--min-length`, `--tolerance`, `--min-athletes`, `--cell`, `--year-min`, `--year-max`. Tarda ~2 min.

## Hallazgos sobre los datos
- **El espaciado entre vértices es igual a pie y en bici** (mediana 13 m, p95 41 m, p99 63 m, p99,9 ≈ 110 m). Las trazas vienen remuestreadas por distancia, no por tiempo.
- Por eso el umbral inicial de 30 m era malo: cortaba el 32 % del largo válido. Con **100 m** se descarta el 0,15 % de los segmentos (1,2–1,6 % del largo): son las rectas.
- Cada actividad viene dividida en **muchas partes cortas** (mediana 3 vértices por parte). Filtrando parte por parte se perdía casi todo por largo mínimo; hay que unirlas primero.

## Resultados (box-test, 80 km²)

| | Pie | Bici | Total |
| --- | --- | --- | --- |
| Actividades conservadas | 1.344 | 12.659 | 14.003 |
| Atletas | 145 | 185 | 243 |
| Largo conservado | 13.401 km | 151.784 km | — |

- 6.076 actividades no dejaron ningún tramo válido dentro del área (solo la rozaban).
- Celdas candidatas (≥ 3 atletas): **8,15 % del área**. Solo pie 161.571 · solo bici 575.574 · ambas 797.988 · solo sumando clases 96.488.
- Celdas según mínimo de atletas: ≥1: 2,75 M · ≥2: 1,95 M · ≥3: 1,63 M · ≥5: 1,34 M · ≥10: 1,02 M · ≥20: 0,76 M. El salto grande está entre 1 y 2 atletas (−29 %): ahí está la mayor parte del ruido.
- Máximo: 167 atletas en una celda; 8.649 pasadas sin filtrar en la celda más transitada.

![Antes (pasadas sin filtrar) y después (≥ 3 atletas)](../../outputs/gt_gnss/comparacion.png)

## Salidas (`outputs/gt_gnss/`)

| Archivo | Contenido |
| --- | --- |
| `gnss_atletas_pie.tif`, `gnss_atletas_bici.tif`, `gnss_atletas_total.tif` | Atletas distintos por celda de 2 m |
| `gnss_candidatos.tif` | 1 pie · 2 bici · 3 ambas · 4 solo sumando clases (≥ 3 atletas) |
| `gnss_pasadas_sin_filtrar.tif` | Pasadas originales, para comparar |
| `gnss_filtrado.shp` | Trazas filtradas (174 MB), **sin identificador de atleta** |
| `comparacion.png`, `resumen.json` | Vista rápida y parámetros/conteos |

## Límites
- Sin revisión contra la imagen Pléiades ni contra OSM todavía: los umbrales (100 m, 3 atletas, 4 m) están calibrados solo con la distribución de los datos y una inspección visual general.
- El campo «saltos descartados» de `resumen.json` está inflado: incluye los saltos artificiales entre partes no contiguas de una misma actividad. No sirve como medida del ruido GNSS.
- El resultado es un **haz ancho** (máscara), no una línea. Falta extraer el eje.
- Pocas personas: 243 atletas. En rutas poco usadas, 3 atletas puede ser demasiado exigente.

## Siguientes pasos
- Revisar en QGIS `gnss_candidatos.tif` sobre Pléiades y OSM; ajustar umbrales.
- Extraer el eje del haz → `LineString` (mismo método que [[TF-03 Polígonos de ruta a LineString]]; requiere agregar una librería de esqueletización).
- Filtro OSM y fusión por clases de evidencia → [[INS-04 Rutas OpenStreetMap]].
