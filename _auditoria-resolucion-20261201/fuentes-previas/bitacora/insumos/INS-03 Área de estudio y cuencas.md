---
tipo: insumo
id: INS-03
estado: parcial
creado: 2026-11-13
actualizado: 2026-11-13
tags: [insumo, area-estudio, cuencas, vector]
---

# INS-03 · Área de estudio y cuencas

↑ [[00 Maestro - Acceso Montaña]]

## Área de prueba actual: `box-test`
- `insumos/shapes/box-test.shp` (creado 2026-11-11).
- Recorte resultante: 20.032 × 16.000 px a 0,5 m ≈ **10,0 × 8,0 km**.
- Origen superior izquierdo (EPSG:32719): x 355.892 · y 6.317.961,5.
- Usado en [[PIPE-01 Identificación de rutas con SAM3]].

## Cuencas ZPEC (áreas candidatas)
- Fuente: `insumos/shapes/Cuencas_Locales_LB.shp` (campo `ZPEC`).
- Script: `R/get_cuencas.R` — une subcuencas por clase ZPEC, calcula área km² y bbox.
- Salidas: `insumos/cuencas/cuencas_zpec.gpkg` (capas `cuencas`, `bbox`) y `cuenca_zpec_1..5.gpkg` (una por área de estudio).

## Otros insumos vectoriales
| Archivo | Contenido | Uso posible |
| --- | --- | --- |
| `insumos/shapes/USOS_DEL_SUELO.shp` | Uso de suelo | Estratificar errores por cobertura |
| `insumos/canal-montaña/` | Segmentos, `peakschile.csv`, rasters nacionales | Rutas existentes / línea base (⚠️ revisar contenido) |

## Pendientes
- [ ] Decidir zona piloto definitiva (¿una cuenca ZPEC?) con criterio: cobertura Pléiades ∩ cobertura GNSS ∩ posibilidad de validación.
- [ ] Documentar `insumos/canal-montaña/` en una nota propia si se usa como línea base.

## Actividades relacionadas
- [[ACT-2026-11-06 Cuencas ZPEC como áreas candidatas]]
