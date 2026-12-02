"""Esquemas editoriales reproducibles; no lee ni recalcula resultados científicos.

SVG para el libro y HTML autocontenido para ampliación. Dibujos conceptuales,
sin escala espacial: no representan nuevos resultados ni observaciones.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parents[1] / 'images/diagramas'
INK, MUTED, PAPER, RULE = '#313135', '#4c4c4d', '#fafaf7', '#cbcfd4'
GOLD, TINT, TEAL = '#876a00', '#fff4c7', '#087f8c'


def text(x, y, value, size=24, weight=400, color=INK):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>'


def rect(x, y, w, h, fill='white', stroke=RULE, dashed=False):
    dash = ' stroke-dasharray="8 4"' if dashed else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'


def arrow(path, slug, dashed=False):
    dash = ' stroke-dasharray="8 4"' if dashed else ''
    return f'<path d="{path}" fill="none" stroke="{MUTED}" stroke-width="2" marker-end="url(#{slug}-arrow)"{dash}/>'


def lines(x, y, values, size=24):
    return ''.join(text(x, y + i * 32, v, size) for i, v in enumerate(values))


def save(slug, title, desc, content, footer, height=720):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 {height}" role="img" aria-labelledby="{slug}-title {slug}-desc"><title id="{slug}-title">{escape(title)}</title><desc id="{slug}-desc">{escape(desc)}</desc><defs><style>text{{font-family:Arial,sans-serif}}</style><marker id="{slug}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0,8 3,0 6" fill="{MUTED}"/></marker></defs><rect width="1280" height="{height}" fill="{PAPER}"/>{text(40,56,title,32,600)}{content}<path d="M40 {height-104} H1240" stroke="{RULE}"/>{text(40,height-64,footer,20,color=MUTED)}{text(40,height-28,'Esquema conceptual · sin escala ni nuevas mediciones · edición documental 1 dic. 2026',20,color=MUTED)}</svg>'''
    OUT.mkdir(exist_ok=True)
    (OUT / (slug + '.svg')).write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + svg)
    (OUT / (slug + '.html')).write_text(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>body{{margin:0;background:{PAPER}}}svg{{display:block;width:100%;height:auto}}</style></head><body>{svg}</body></html>')


# Representaciones: misma bifurcación didáctica en cuatro formatos.
slug = 'productos-proceso'
body = text(40,100,'La forma del dato cambia. La red exige operaciones y controles adicionales.',24,color=MUTED)
for x in (304, 624, 944):
    body += arrow(f'M{x} 316 H{x+56}',slug,dashed=x==944)
for i, x in enumerate((40,360,680,1000)):
    w = 264 if i<3 else 240
    body += rect(x,148,w,416,fill=TINT if i==3 else 'white',stroke=GOLD if i==3 else RULE,dashed=i==3)
    body += text(x+16,188,['1 · Tiles','2 · Máscara','3 · Eje raster','4 · Red vectorial'][i],24,600)
    # Área ilustrada; los rectángulos son celdas esquemáticas, no datos reales.
    if i==0:
        body += f'<rect x="{x+24}" y="220" width="216" height="192" fill="#e8efea"/>'
        body += f'<path d="M{x+48} 388 L{x+120} 316 L{x+192} 252 M{x+120} 316 L{x+216} 340" stroke="#8b9d88" stroke-width="16" fill="none"/>'
        for u in (96,168):body+=f'<path d="M{x+u} 220 V412" stroke="white" stroke-width="4"/>'
        for y in (284,348):body+=f'<path d="M{x+24} {y} H{x+240}" stroke="white" stroke-width="4"/>'
    elif i in (1,2):
        for cx in range(12):
            for cy in range(12):
                on = abs(cy-(11-cx)) <= (1 if i==1 else 0) or (cx>=5 and abs(cy-6)<= (1 if i==1 else 0))
                body+=f'<rect x="{x+24+cx*16}" y="{220+cy*16}" width="16" height="16" fill="{GOLD if on and i==1 else TEAL if on else "#f2f3f0"}" stroke="white" stroke-width=".5"/>'
    else:
        body+=f'<path d="M{x+32} 388 L{x+104} 316 L{x+192} 236 M{x+104} 316 L{x+208} 332" stroke="{INK}" stroke-width="4" fill="none"/>'
        for px,py in [(32,388),(104,316),(192,236),(208,332)]:
            body+=f'<circle cx="{x+px}" cy="{py}" r="8" fill="white" stroke="{INK}" stroke-width="2"/>'
    body+=lines(x+16,452,[['Imagen dividida','en ventanas'],['Superficie propuesta','por SAM'],['Trazado de un píxel','para medir distancias'],['Nodos y aristas','Conexiones revisadas']][i],20)
    body+=text(x+16,536,'PENDIENTE' if i==3 else 'DISPONIBLE',20,600,GOLD if i==3 else TEAL)
save(slug,'De la imagen al producto de red','Representaciones ilustrativas: tiles, máscara, eje raster y red vectorial pendiente.',body,'Borde y flecha discontinuos: transformación pendiente hacia la red. Nodos dibujados: cruces y extremos.')

# Jerarquía de dominios: cantidades de ventanas, sin sumar superficies solapadas.
slug='roles-espaciales'
body=text(40,100,'El número de ventanas explica la selección, no el área de los sectores.',24,color=MUTED)
body+=arrow('M360 228 H440',slug)
body+=arrow('M560 284 V320 Q560 328 552 328 H224 Q216 328 216 336 V400',slug)
body+=arrow('M680 284 V352 Q680 360 672 360 H648 Q640 360 640 368 V400',slug)
body+=arrow('M800 284 V320 Q800 328 808 328 H1056 Q1064 328 1064 336 V400',slug)
body+=rect(40,168,320,116)+text(64,212,'361 ventanas',32,600)+text(64,252,'Recorte box-test',24)
body+=rect(440,168,800,116)+text(464,212,'130 tiles de zona_eval',32,600)+text(464,252,'Manifiesto congelado de la campaña',24)
for x,title,count,words,fill,stroke in [
    (40,'Desarrollo','84 tiles',['Comparar parámetros','E03–E06 evaluados'],'#eff8f7',TEAL),
    (464,'Reserva propuesta','36 tiles',['Evaluación posterior','Sin métricas de campaña'],TINT,GOLD),
    (888,'No admitidos','10 tiles',['Solapan huellas reservadas','No entran a desarrollo'],'#f0f1f2',MUTED),
]:
    body+=rect(x,400,352,188,fill,stroke)+text(x+24,440,title,28,600)+text(x+24,480,count,28,600)+lines(x+24,524,words,20)
body+=text(40,636,'Separación excluida: 1,564 km² por diferencia geométrica; no es la suma de esos 10 tiles.',24)
save(slug,'Para qué se usa cada sector','De 361 ventanas, 130 corresponden a zona_eval: 84 de desarrollo, 36 de reserva y 10 no admitidas por solape de huellas.',body,'La reserva necesita anotación y revisión. La zona fue explorada antes: no es una prueba externa independiente.',800)

# Dependencias de cierre: la revisión de referencia no se sustituye por más ensayos.
slug='condiciones-cierre'
body=text(40,100,'La configuración y la referencia deben cerrarse antes de la evaluación final.',24,color=MUTED)
for x in (304,608,912):body+=arrow(f'M{x} 236 H{x+40}',slug)
body+=arrow('M1096 324 V424',slug)
body+=arrow('M608 496 H952',slug)
for x,title,words,pending in [
    (40,'Productos actuales',['Máscaras y ejes','E03–E06 evaluados'],False),
    (344,'Limpieza · E07',['Resolución fija','Controles comparables'],True),
    (648,'Red · E14',['Exportar y nodificar','Auditar conexiones'],True),
    (952,'Candidatos · E15',['Ablaciones y cierre','Sin elegir en reserva'],True),
]:
    body+=rect(x,156,264 if x<952 else 288,168,dashed=pending)+text(x+16,196,title,24,600)+lines(x+16,240,words,20)
body+=rect(40,424,568,144,dashed=True)+text(64,464,'Revisión pendiente · E01/E02',24,600)+lines(64,504,['Revisar clases, visibilidad, fechas y causas','Anotar y versionar; revisar diseño espacial'],20)
body+=rect(952,424,288,144,TINT,GOLD,True)+text(976,464,'Evaluación · E16',24,600)+lines(976,504,['Comparación final','Sin reajuste posterior'],20)
body+=text(40,608,'Ramas condicionales E08–E13 sólo si el diagnóstico las justifica. Entrega reproducible: E17.',24)
save(slug,'Dos condiciones para cerrar la etapa','Cerrar la configuración y revisar la referencia son requisitos separados de la evaluación final.',body,'Borde continuo: producto disponible. Borde discontinuo: trabajo pendiente. Flechas: dependencias.',768)
# Comparación de grillas: objetos independientes, sin flecha que invente linaje.
import json
audit = json.loads((OUT.parents[1] / 'datos/auditoria-resolucion.json').read_text())
slug = 'resolucion-muestreo'
body = text(40,100,'Tres productos distintos; su tamaño de celda no mide por sí solo el detalle óptico.',24,color=MUTED)
resolutions = [audit['indices_proveedor'][0]['pixel_declarado_m'][0],
               audit['rasters'][0]['pixel_m'][0], next(r['pixel_m'][0] for r in audit['rasters'] if r['archivo'].endswith('/trails_r200/eje.tif'))]
for i, (x, resolution) in enumerate(zip((40,464,888), resolutions)):
    body += rect(x,148,352,476,TINT if i==1 else 'white',GOLD if i==1 else RULE)
    value = f'{resolution:g}'.replace('.', ',')
    body += text(x+24,192,['MS · '+value+' m','Mosaico · '+value+' m','Eje E06 · '+value+' m'][i],28,600)
    body += text(x+48,232,'8 m × 8 m ilustrativos',20,color=MUTED)
    n = round(8/resolution)
    step = 256/n
    for j in range(n):
        for k in range(n):
            body += f'<rect x="{x+48+j*step:g}" y="{252+k*step:g}" width="{step:g}" height="{step:g}" fill="#f2f3f0" stroke="#92999e" stroke-width="1"/>'
    body += lines(x+24,556,[['Índices del proveedor','4 bandas; producto MS'],['Cabecera de C16_17.tif','3 bandas; origen pendiente'],['Eje guardado de E06','Elección de procesamiento']][i],20)
body += text(40,660,'Sin flechas de transformación: el vínculo entre los productos MS y el mosaico no está probado.',24)
save(slug,'Una grilla fina no prueba mayor detalle','Comparación conceptual entre muestreo MS, celda del mosaico y grilla del eje; no representa datos ópticos.',body,'Cuadrículas hipotéticas de igual extensión. No son recortes reales ni reconstruyen el procesamiento.',800)
print('4 diagramas conceptuales generados como HTML y SVG.')
