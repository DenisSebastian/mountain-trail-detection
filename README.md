# Libro de experimentación de rutas de montaña

Desde la raíz del proyecto: `quarto render book-montain`.
Vista previa: `quarto preview book-montain`.
Salida: `book-montain/docs/index.html`.

Estructura, mantenimiento y fuentes: `reproducibilidad/index.qmd`.
El libro base está conservado en `_base-original/`; `style.css` permanece intacto.
Solo se renderizan las páginas declaradas en `_quarto.yml`.
Las figuras y tablas tienen procedencia en `datos/inventario-recursos.json`.
No se ejecuta código científico durante el render.

## Lectura de la edición del 16 de diciembre de 2026

La portada y cuatro capítulos concentran el trabajo vigente. La [documentación técnica](legacy/index.qmd) reúne las pruebas que sustentan las decisiones, los procedimientos y los antecedentes. Se conserva la ruta del índice para mantener los enlaces existentes. El orden figura en `_quarto.yml` y `datos/estructura-libro.json`. La versión previa se conserva en `_antes-legacy-20261216/`.

Antes del render, ejecutar `python/.venv/bin/python book-montain/herramientas/auditar_resolucion.py --check` desde la raíz del proyecto. Después, ejecutar `python3 book-montain/herramientas/verificar_libro.py`.
