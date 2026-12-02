---
tipo: proyecto
id: PRY-02
creado: 2026-11-13
actualizado: 2026-12-02
tags: [proyecto, decisiones]
---

# PRY-02 · Registro de decisiones

↑ [[00 Maestro - Acceso Montaña]]

Agregar una fila por decisión. Si una decisión se revierte, no borrar: marcar estado **reemplazada** y agregar la nueva.

| ID | Fecha | Decisión | Razón | Estado | Nota |
| --- | --- | --- | --- | --- | --- |
| D-01 | 2026-10-28 | Primera prioridad: prueba de concepto con mapa piloto revisado por expertos | Acotar alcance verificable | vigente | [[ACT-2026-10-28 Idea inicial y reunión]] |
| D-02 | 2026-10-28 | No usar descarga masiva de teselas Google/Bing | Términos de uso lo prohíben | vigente | [[PRY-01 Contexto y objetivos]] |
| D-03 | 2026-11-11 | Imagen base: Pléiades 0,5 m (C16_17) | Disponible, alta resolución, licencia propia | redacción reemplazada por D-22; se conserva el archivo | [[INS-01 Imagen satelital Pléiades]] |
| D-04 | 2026-11-11 | SAM 3 zero-shot con prompt de texto como primer método | Sin etiquetas disponibles; resultado rápido | vigente | [[PIPE-01 Identificación de rutas con SAM3]] |
| D-05 | 2026-11-11 | Tiles 1.008 px con solape ≥128 px | 1.008 = entrada nativa SAM 3; solape evita cortes en bordes | vigente | [[ACT-2026-11-11 Recorte y teselado Pléiades]] |
| D-06 | 2026-11-11 | Contraste 16→8 bits con percentiles 2–98 globales | Evita diferencias de contraste entre tiles | vigente | [[ACT-2026-11-11 Recorte y teselado Pléiades]] |
| D-07 | 2026-11-11 | Prompt `paths` sobre `dirt paths` y `trails` | Mejor resultado en prueba de 3 tiles | vigente | [[ACT-2026-11-11 SAM3 prueba y corrida completa]] |
| D-08 | 2026-11-11 | `confidence_threshold = 0,2` (exploratorio) | Con 0,5 desaparecían trazas plausibles | provisional | [[ACT-2026-11-11 SAM3 prueba y corrida completa]] |
| D-09 | 2026-11-11 | Mosaico por unión OR de tiles solapados | Simple; maximiza continuidad | provisional | [[PIPE-01 Identificación de rutas con SAM3]] |
| D-10 | 2026-11-13 | **Producto final = `LineString` de rutas** | Representa el eje del sendero; útil para red y validación | vigente | [[PRY-01 Contexto y objetivos]] |
| D-11 | 2026-11-13 | Bitácora en Obsidian con maestro + subnotas | Control y registro de la investigación | vigente | [[ACT-2026-11-13 Creación de la bitácora]] |
| D-12 | 2026-11-16 | GT por opción C: candidatos automáticos GNSS + OSM («plata») + revisión manual de una muestra de tiles («oro») | Evita circularidad con GNSS, acota el costo humano, geometría precisa en la muestra | **propuesta** (falta acuerdo del equipo) | [[GT-00 Ground truth - estrategia]] |
| D-13 | 2026-11-16 | Filtro GNSS: corte a 100 m entre vértices, frecuencia = atletas distintos por celda de 2 m, mínimo 3 | 100 m ≈ p99,9 del espaciado real; contar atletas evita inflar rutas repetidas por una persona | provisional (falta revisar sobre imagen) | [[ACT-2026-11-16 Filtro GNSS para ground truth]] |
| D-14 | 2026-11-16 | Eje GNSS por núcleo de densidad (≥ 40 % del máximo local en 30 m) + esqueleto; poda 25 m, aislados 150 m, unión de extremos ≤ 40 m | El eje debe seguir la cresta de uso y no el centro de un haz ancho | provisional (sin calibrar) | [[ACT-2026-11-16 Eje del haz GNSS a LineString]] |
| D-15 | 2026-11-26 | Organizar la optimización en zona_eval mediante E00–E17, reutilizando tiles y conservando la base y resultados históricos | Mejorar recuperación, geometría y costo con trazabilidad y decisiones por rama | plan documentado; experimentos pendientes | [[PRY-04 Plan de optimización SAM3 en zona_eval]] |
| D-16 | 2026-11-26 | Tratar la prueba histórica como diagnóstico exploratorio y preparar evaluación local revisada antes de seleccionar nuevos candidatos | La prueba previa ya se consultó; el GT OSM+GNSS no es exhaustivo | diseño propuesto para E01 | [[PRY-04 Plan de optimización SAM3 en zona_eval]] |
| D-17 | 2026-11-26 | Proponer reserva del 25 % por corte en el eje mayor, con desarrollo formado únicamente por tiles sin solape con las huellas de reserva | Separar el contexto de las entradas sin elegir sectores por desempeño de SAM | implementado; representatividad pendiente de revisión | `python/DESARROLLO.md` |
| D-18 | 2026-11-26 | Ejecutar E03 como comparación exploratoria sobre GT auxiliar y desarrollo aislado; mantener pendiente la promoción científica | Avanzar la comparación de prompts sin dar por anotada ni independiente la referencia | vigente para esta campaña | `python/DESARROLLO.md` |
| D-19 | 2026-11-27 | Mantener trails con confianza 0,20 y máscara 0,50 tras E04; no promover 0,30 ni 0,70 como configuración base | No cumplen mejora práctica de recuperación; 0,30 pierde concordancia y 0,70 no mejora F1 de forma concluyente | provisional; GT auxiliar | [[ACT-2026-11-27 Sensibilidad al umbral de máscara E04]] |
| D-20 | 2026-11-27 | Mantener trails, confianza 0,20 y máscara 0,50 tras E05; pasar a estudiar vectorización en E06 | Mayor F1 observado en la grilla y ninguna alternativa cumple el margen práctico; equivalencia del caché verificada con 252 máscaras | provisional; GT auxiliar | [[ACT-2026-11-27 Interacción confianza y máscara E05]] |
| D-21 | 2026-11-27 | Mantener resolución de ejes 2 m para E07, con referencia muestreada fija a 2 m | Sin mejora práctica a 0,5/1 m; mayor costo de tiempo y memoria; comparación aislada sin cierre ni filtro | provisional; no cambia limpieza histórica | [[ACT-2026-11-27 Resolución de ejes E06]] |
| D-22 | 2026-12-01 | Describir C16_17 como mosaico con celdas de 0,5 m; distinguir productos MS declarados a 2 m; no afirmar resolución efectiva ni pansharpening sin procedencia | Cabeceras y seis índices del proveedor auditados; falta registro de generación del mosaico | vigente para descripción; procedencia pendiente | `book-montain/materiales/pleiades.qmd`, `book-montain/datos/auditoria-resolucion.json` |
| D-23 | 2026-12-01 | Mantener limpieza histórica y OR tras E07/E12; conservar red sin reconexión tras E13 | Ninguna alternativa cumple el margen práctico; cero enlaces pasan criterios registrados | provisional; evaluación de desarrollo | [[ACT-2026-12-01 Cierre automático e informes de optimización]] |
| D-24 | 2026-12-01 | Entregar dos redes con conservación de arcos y longitud e informes y reproducción de desarrollo; mantener E16 pendiente | Sin anotación/acta revisada no se puntúa reserva ni se declara validación final | entrega de desarrollo; no validación científica final | [[ACT-2026-12-01 Cierre automático e informes de optimización]] |
| D-25 | 2026-12-01 | Versionar plantilla y entrega v2 para declarar MultiPolygon coherente con su fuente | Corregir formato de capa guía, preservando v1 y sin cambiar datos experimentales | vigente; corrección de formato documentada | [[ACT-2026-12-01 Cierre automático e informes de optimización]] |
| D-26 | 2026-12-02 | Congelar `trails` 0,20/0,50, ejes 2 m, cierre 1/min20, fusión OR y sin reconexión como candidato para piloto en escena general; conservar `paths` como comparador | Mayor F1 exploratorio y concordancia en desarrollo; ninguna alternativa superó la regla práctica. E07 min0 tuvo F1 puntual apenas 0,062 pp mayor, sin mejora práctica concluyente | provisional; referencia auxiliar; no validado en escena general | [[SINT-01 Configuración seleccionada y transferencia a escena general]] |
