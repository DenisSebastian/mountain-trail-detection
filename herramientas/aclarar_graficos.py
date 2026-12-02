"""Mejora rótulos y leyendas desde los SVG científicos originales, sin recalcular métricas."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json,math,re,hashlib
from html import escape
B=Path(__file__).resolve().parents[1];R=B.parent;ns='{http://www.w3.org/2000/svg}'
I=json.loads((B/'datos/inventario-recursos.json').read_text()); origins={r['copia']:r['origen'] for r in I['recursos']}
def label(s):
 if s=='sam3_paths_756_c020':return 'Tile 756 px · confianza 0,20'
 if s=='sam3_paths_c020':return 'Tile 1008 px · confianza 0,20'
 if s.startswith('sam3_zona_c'):return 'SAM · confianza '+{'020':'0,20','035':'0,35','050':'0,50'}[s[-3:]]
 m=re.fullmatch('(base_)?cierre([012])_min(0|20|50)',s)
 if m:return ('Base · ' if m[1] else '')+f'Cierre {m[2]} px · mínimo {m[3]} m'
 m=re.fullmatch('semilla(035|050)_(extension(20|50|100)m|sin_limite)',s)
 if m:return 'Semilla '+('0,35' if m[1]=='035' else '0,50')+' · '+(m[3]+' m' if m[3] else 'sin límite')
 return s
report=[]
for p in (B/'images/resultados').glob('*.svg'):
 rel=str(p.relative_to(B));src=R/origins[rel];root=ET.parse(src).getroot(); children=list(root);names={}
 for i,e in enumerate(children):
  if e.tag==ns+'circle':
   nxt=children[i+1];names[e.attrib['fill']]=nxt.text
 concord='concordancia' in p.name;title='Concordancia de longitud predicha' if concord else 'Cobertura de la referencia'
 context='GNSS histórico · box-test' if p.name.startswith('tiles') else 'OSM + GNSS · zona_eval histórica'
 n=len(names);height=824+math.ceil(n/2)*40
 parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 {height}" role="img" aria-labelledby="{p.stem}-title {p.stem}-desc">',f'<title id="{p.stem}-title">{title}</title>',f'<desc id="{p.stem}-desc">Tolerancia en metros y proporción de longitud en porcentaje. Colores: variantes. Línea segmentada: ajuste. Continua: prueba. Línea vertical punteada: tolerancia principal de 10 m. No se muestran intervalos de confianza.</desc>','<style>text{font-family:Arial,sans-serif;fill:#313135}.title{font-size:32px;font-weight:600}.label{font-size:24px}.small{font-size:22px}</style>',f'<rect width="1280" height="{height}" fill="#fafaf7"/>',f'<text x="104" y="48" class="title">{title}</text>',f'<text x="104" y="88" class="small">{context} · razones de longitud, no conteos de caminos</text>']
 left,top,w,h=112,152,1104,400
 for tick in (0,25,50,75,100):
  y=top+h*(1-tick/100);parts += [f'<line x1="{left}" y1="{y}" x2="{left+w}" y2="{y}" stroke="#d9e1e5"/>',f'<text x="{left-16}" y="{y+8}" text-anchor="end" class="small">{tick}</text>']
 for tick in (0,5,10,15,20,25,30):
  x=left+w*tick/30;parts.append(f'<text x="{x}" y="588" text-anchor="middle" class="small">{tick}</text>')
 parts += ['<text x="664" y="632" text-anchor="middle" class="label">Tolerancia de correspondencia (m)</text>',f'<text x="36" y="352" transform="rotate(-90 36 352)" text-anchor="middle" class="label">{("Longitud predicha próxima al GT" if concord else "Longitud GT recuperada")} (%)</text>']
 x=left+w/3;parts += [f'<line x1="{x}" y1="{top}" x2="{x}" y2="{top+h}" stroke="#687782" stroke-width="2" stroke-dasharray="2 10"/>',f'<text x="{x+12}" y="136" class="small">10 m · tolerancia principal</text>']
 # Se transforman sólo coordenadas de dibujo: misma secuencia y puntos de cada curva original.
 for e in root.findall(ns+'polyline'):
  pts=[]
  for token in e.attrib['points'].split():
   x,y=map(float,token.split(','));pts.append(f'{left+(x-55)/650*w:.5f},{top+(y-25)/250*h:.5f}')
  dash=' stroke-dasharray="12 8"' if 'stroke-dasharray' in e.attrib else ''
  parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{e.attrib["stroke"]}" stroke-width="3"{dash}/>')
 parts+=['<line x1="104" y1="676" x2="180" y2="676" stroke="#313135" stroke-width="3" stroke-dasharray="12 8"/>','<text x="196" y="684" class="small">Ajuste · selección exploratoria</text>','<line x1="680" y1="676" x2="756" y2="676" stroke="#313135" stroke-width="3"/>','<text x="772" y="684" class="small">Prueba · diagnóstico histórico</text>','<text x="104" y="724" class="small">Las líneas segmentadas no son límites de incertidumbre. No se dibujan IC.</text>']
 for i,(color,name) in enumerate(names.items()):
  x=104+(i%2)*576;y=772+(i//2)*40
  parts.extend([f'<circle cx="{x+8}" cy="{y-8}" r="7" fill="{color}"/>',f'<text x="{x+28}" y="{y}" class="small">{escape(label(name))}</text>'])
 parts.append(f'<text x="104" y="{height-20}" class="small">Más tolerancia permite mayor distancia; una subida hacia la derecha no implica mejorar SAM.</text></svg>')
 p.write_text('\n'.join(parts));report.append({'grafico':rel,'origen':str(src.relative_to(R)),'curvas':len(root.findall(ns+'polyline')),'variantes':n,'cambio':'Rótulos, leyendas y transformación afín del dibujo; sin cambio de series o métricas'})
 for r in I['recursos']:
  if r['copia']==rel:r['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();r['transformacion']='Reorganización de rótulos y leyendas; mismas curvas originales. Ver datos/revision-graficos.json.'
(B/'datos/revision-graficos.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));(B/'datos/inventario-recursos.json').write_text(json.dumps(I,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
