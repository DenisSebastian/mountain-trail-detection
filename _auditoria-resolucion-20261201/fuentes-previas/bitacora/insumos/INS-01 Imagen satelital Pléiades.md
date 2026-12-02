---
tipo: insumo
id: INS-01
estado: en-uso
creado: 2026-11-13
actualizado: 2026-11-13
tags: [insumo, pleiades, satelite, raster]
---

# INS-01 · Imagen satelital Pléiades

↑ [[00 Maestro - Acceso Montaña]] · Usado en: [[PIPE-01 Identificación de rutas con SAM3]]

## Ficha

| Campo | Valor |
| --- | --- |
| Archivo | `insumos/pleiades/C16_17.tif` (4,4 GB, fecha archivo 2017-11-10) |
| Sensor | Pléiades 1A / 1B (Airbus), producto ortorrectificado (`ORT`) |
| Bandas | 3, `uint16`, sin nombres de banda declarados |
| Resolución | 0,5 m/píxel (pansharpened) |
| Tamaño | 48.836 × 88.984 px ≈ 24,4 × 44,5 km |
| CRS | EPSG:32719 (WGS 84 / UTM 19S) |
| Extensión | x 347.682–372.100 · y 6.292.510–6.337.002 |
| `nodata` | 65535 |
| Formato | GeoTIFF teselado 128 × 128, LZW |

## Escenas fuente (previews)

En `insumos/pleiades/preview/` hay 6 escenas; el mosaico C16_17 se habría construido con ellas (⚠️ confirmar):

| Satélite | Fecha adquisición (UTC) |
| --- | --- |
| PHR1B | 2016-02-23 14:50 |
| PHR1A | 2017-02-08 14:49 |
| PHR1A | 2017-02-15 14:46 |
| PHR1A | 2017-02-20 14:57 |
| PHR1B | 2017-02-21 14:50 |
| PHR1B | 2017-02-21 14:51 |

Verano austral (febrero): poca nieve, sombras largas en laderas sur a esa hora.

## Productos derivados

| Producto | Ruta | Descripción |
| --- | --- | --- |
| Recorte box-test | `insumos/pleiades/C16_17_box-test.tif` | 20.032 × 16.000 px, 83 MB, DEFLATE, origen (355.892; 6.317.961,5) |
| Tiles | `insumos/pleiades/tiles/` | 361 PNG RGB 8 bits, 1.008 px, solape ≥128 px |
| Metadatos tiles | `tiles/manifest.csv`, `tiles/metadata.json` | Ventanas, límites, contraste p2–p98 |

## Pendientes / dudas
- [ ] Confirmar orden de bandas (¿1=R, 2=G, 3=B?) con metadatos DIMAP del proveedor.
- [ ] Confirmar si existe banda NIR (producto 4 bandas) — útil para separar vegetación de senderos.
- [ ] Confirmar fecha efectiva de cada zona del mosaico (puede mezclar 2016 y 2017).
- [ ] Licencia: ¿permite publicar figuras y derivados en el paper?
- [ ] Desfase temporal imagen (2016–2017) vs. trazas GNSS (recientes) → ver [[PRY-03 Preguntas de investigación]].

## Actividades relacionadas
- [[ACT-2026-11-11 Recorte y teselado Pléiades]]
