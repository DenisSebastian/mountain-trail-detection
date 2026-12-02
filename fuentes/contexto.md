---
tipo: proyecto
id: PRY-01
creado: 2026-11-13
actualizado: 2026-11-13
tags: [proyecto, contexto, objetivos]
---

# PRY-01 · Contexto y objetivos

↑ [[00 Maestro - Acceso Montaña]] · Fuente extendida: `idea.md`, `presentacion-reunion.md`

## Origen
Invitación a colaborar de un investigador vinculado a la Universidad de Queensland (Australia). Para el CIT abre una línea de investigación sobre montaña y una publicación científica, con métodos transferibles a otros territorios.

## Problema
Parte de los accesos usados por las personas no está cartografiada, está desactualizada o sin clasificación homogénea. La imagen muestra **trazas físicas**; el GNSS muestra **uso**. Ambas fuentes son imperfectas: una marca visible puede no ser transitable y la densidad de trazas refleja sesgos de quienes registran.

## Objetivo general (etapa actual)
Demostrar y evaluar, en una zona piloto acotada, un flujo capaz de detectar rutas de montaña y entregarlas como **red de `LineString`** a partir de imagen de alta resolución y trazas GNSS.

## Objetivos específicos
1. Definir zona piloto y qué cuenta como ruta/sendero → [[INS-03 Área de estudio y cuencas]].
2. Reunir insumos con permisos claros → [[INS-01 Imagen satelital Pléiades]], [[INS-02 Trazas GNSS]].
3. Identificar rutas con IA → [[PIPE-01 Identificación de rutas con SAM3]].
4. Integrar GNSS en pre y postproceso → [[TF-01 GNSS en preproceso - filtro de tiles]], [[TF-02 GNSS en postproceso - falsos positivos]].
5. Convertir a `LineString` y conectar la red → [[TF-03 Polígonos de ruta a LineString]], [[TF-04 Unión de segmentos cortados]].
6. Validar y medir calidad → [[TF-05 Validación y métricas]].
7. Escribir el paper.

## Producto
- **Final:** red de rutas `LineString` georreferenciada, con atributos de confianza/evidencia (imagen, GNSS o ambas).
- **Intermedios:** máscaras raster, polígonos de ruta, heatmap GNSS.

## Interpretación clave
«Ruta detectada» = evidencia cartográfica de una traza. No implica ruta segura, pública, autorizada ni recomendada.

## Modelos considerados
- **SAM 3** (en uso, zero-shot con texto).
- YOLO-seg, U-Net (supervisados; requieren etiquetas) — posibles comparaciones futuras.
- Línea base: rutas existentes / digitalización manual.
