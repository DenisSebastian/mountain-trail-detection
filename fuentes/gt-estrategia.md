---
tipo: ground-truth
id: GT-00
estado: en-analisis
creado: 2026-11-16
actualizado: 2026-11-16
tags: [ground-truth, validacion, gnss, osm, estrategia]
---

# GT-00 · Ground truth: estrategia y comparación de opciones

↑ [[00 Maestro - Acceso Montaña]] · Sirve a: [[TF-05 Validación y métricas]] · Insumos: [[INS-02 Trazas GNSS]] · [[INS-04 Rutas OpenStreetMap]] · [[INS-01 Imagen satelital Pléiades]]

## Por qué es crítico
Sin una **verdad de referencia (GT)** en formato `LineString` no se puede medir ningún modelo ni comparar variantes del pipeline. Es el requisito de entrada del paper.

## Insumos disponibles

| Insumo | Fortaleza | Debilidad |
| --- | --- | --- |
| **Trazas GNSS** (Strava, gris) | Forma real y detallada del recorrido; evidencia de uso; muchas repeticiones | Ruido: líneas rectas por pérdida de señal, error 3–15 m, haz ancho; 91 % son bicicleta en el box-test |
| **OSM** (rojo) | Línea única, limpia y conectada; tiene tipo de vía | Errores de digitalización, simplifica curvas, rutas faltantes; incluye quebradas, líneas eléctricas, etc. |
| **Pléiades 0,5 m** | Lo que el modelo realmente ve; geometría precisa | No muestra uso; sendero invisible bajo vegetación o sombra |

## Opciones

| | [[GT-A Fusión raster OSM + GNSS]] | [[GT-B Digitalización manual]] | [[GT-C Híbrido con revisión humana por muestra]] |
| --- | --- | --- | --- |
| Idea | Rasterizar, sumar ponderado (OSM 0,7 + GNSS 0,3), umbral | Dibujar a mano sobre Pléiades | Candidatos automáticos (A mejorada) + revisión humana solo en tiles muestreados |
| Costo humano | Muy bajo | Muy alto | Medio (acotado por muestra) |
| Escalable a otras zonas | ✅ | ❌ | ✅ (candidatos) / muestra nueva por zona |
| Precisión geométrica | Media (5–15 m) | Alta (1–2 m) | Alta en la muestra |
| Independencia del modelo evaluado | ⚠️ baja si el pipeline usa GNSS | ✅ | ✅ en la muestra |
| Clasificación por tipo | Limitada (tags OSM, tipo de actividad) | ✅ completa | ✅ en la muestra |
| Calidad como GT | «Plata» | «Oro» | «Oro» en muestra + «plata» en todo |
| Defendible en paper | Débil sola | Fuerte | Fuerte y eficiente |

## Recomendación

**Opción C**, que usa A y B como componentes en vez de competir con ellas:

1. Construir **A mejorada** (reglas explícitas en vez de suma ponderada; ver crítica en [[GT-A Fusión raster OSM + GNSS]]) → GT «plata» en toda el área.
2. Hacer **B solo en una muestra estratificada de tiles** (≈ 30–40 de 361), usando los candidatos de A como punto de partida para aceptar / corregir / rechazar / agregar → GT «oro».
3. Reportar métricas del modelo contra el oro; usar la plata para análisis exploratorio y para escalar.
4. Medir la calidad de la plata contra el oro: es un resultado publicable por sí mismo («¿cuánto se puede confiar en un GT automático OSM + GNSS?»).

**Por qué no A sola:** el GT quedaría construido con GNSS y el pipeline también usa GNSS (TF-01, TF-02) → evaluación circular, favorece artificialmente a las variantes con GNSS. Además, A no resuelve el error geométrico.

**Por qué no B completa:** el box-test son 80 km²; digitalizar todo consume semanas-persona y no escala a otras cuencas.

## Dos definiciones de «verdad» (decidir cuál se evalúa)
- **GT-visible:** ruta que se distingue en la imagen 2016–2017. Es la referencia justa para evaluar la **segmentación** (SAM 3).
- **GT-existente:** ruta que existe/se usa, aunque no se vea (bajo árboles, sombra). Es la referencia del **producto final** (red `LineString`).

En la revisión humana (C) se registra el atributo `visible_img` para poder evaluar ambas.

## Estado y próximos pasos
- [ ] Conseguir/guardar la capa OSM en `insumos/` ([[INS-04 Rutas OpenStreetMap]]).
- [ ] Implementar filtros GNSS y OSM de [[GT-A Fusión raster OSM + GNSS]] en el box-test.
- [ ] Definir muestra de tiles y protocolo de anotación ([[GT-C Híbrido con revisión humana por muestra]]).
- [ ] Decidir clases de vía y definición de GT (visible / existente).

## Actividades
- [[ACT-2026-11-16 Análisis de opciones de ground truth]]
