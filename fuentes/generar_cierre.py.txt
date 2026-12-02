"""Figuras documentales de E07/E12/E13 y mapa de redes E14 conservadas.

No ejecuta SAM ni recalcula métricas. Usa geometrías exportadas y tablas existentes.
"""
from pathlib import Path
import json
import hashlib
from html import escape

import numpy as np
import rasterio
from rasterio.windows import from_bounds as window_from_bounds
from rasterio.transform import from_bounds
from rasterio.features import geometry_mask
from rasterio.enums import Resampling
from pyogrio.raw import read
import shapely
from shapely.geometry import mapping
from PIL import Image, ImageDraw, ImageFont

from diagramas_claridad import text, rect, arrow, lines, save

BOOK = Path(__file__).resolve().parents[1]
ROOT = BOOK.parent
CAMPAIGN = ROOT/'outputs/optimizacion/zona_eval_20261126_v1'

# E07: matriz por prompt; el control es la misma celda dentro de cada grupo.
slug='e07-limpieza'
body=text(40,100,'Mismas máscaras y GT; cambia cierre × mínimo de componente en la grilla de 2 m.',24)
body+=arrow('M360 284 H440',slug)+arrow('M800 284 H880',slug)+arrow('M1064 388 V448',slug)
body+=rect(40,168,320,220)+text(64,208,'Entradas fijas',28,600)+lines(64,256,['paths y trails','Confianza 0,20','Máscara 0,50'],24)
body+=rect(440,168,360,400)+text(464,208,'Por cada prompt',28,600)
body+=text(464,248,'Mínimo aislado (m)',20)
for j,m in enumerate([0,20,50]):body+=text(540+j*80,284,str(m),24,600)
for i,c in enumerate([0,1]):
    y=312+i*96;body+=text(464,y+40,'c'+str(c),24,600)
    for j,m in enumerate([0,20,50]):
        x=528+j*80;control=c==1 and m==20
        body+=rect(x,y,64,64,'#fff4c7' if control else '#f2f3f0','#876a00' if control else '#cbcfd4')
        body+=text(x+12,y+40,'base' if control else 'eje',16,600)
body+=text(464,536,'2 prompts × 6 = 12 variantes',20)
body+=rect(880,168,360,220)+text(904,208,'Comparar con control',28,600)+lines(904,256,['Cobertura y concordancia','Cambio pareado e IC','Tolerancia fija: 10 m'],24)
body+=rect(880,448,360,120,'#fff4c7','#876a00')+text(904,488,'Conservar en ambos',28,600)+text(904,532,'Cierre 1 · mínimo 20 m',24)
save(slug,'Limpieza: aislar cierre y filtro','Doce variantes de desarrollo frente al control de cada prompt; se conservan cierre 1 y mínimo 20 m.',body,'c0/c1: iteraciones de cierre. El cierre no garantiza reparar un hueco de longitud máxima fija.')

# E12: tratamientos paralelos; no son pasos consecutivos.
slug='e12-fusion'
body=text(40,100,'Las tres reglas reciben los mismos 84 tiles y máscaras trails 0,20/0,50.',24)
results=json.loads((BOOK/'datos/e12-comparacion.json').read_text())['variantes']
for x,r,title,description in zip([40,464,888],results,['OR','Centro válido','Mayoría estricta'],[
    ['Conservar si algún tile','válido detecta.'],['Elegir el tile cuyo centro','válido está más cerca.'],['Exigir más del 50 %','de tiles válidos; empate 0.']]):
    selected=r['variante']=='OR'
    body+=rect(x,168,352,392,'#fff4c7' if selected else 'white','#876a00' if selected else '#cbcfd4')
    body+=text(x+24,212,title,28,600)+lines(x+24,264,description,20)
    body+=text(x+24,372,'Cobertura '+f'{100*r["cobertura"]:.2f}'.replace('.',',')+' %',24)
    body+=text(x+24,420,'F1 '+f'{100*r["f1_concordancia"]:.2f}'.replace('.',',')+' %',24)
    body+=text(x+24,508,'CONSERVADA' if selected else 'SIN REEMPLAZAR OR',20,600)
save(slug,'Fusión: tres reglas, mismas entradas','Comparación de OR, centro válido y mayoría estricta con conversión y GT comunes.',body,'Métricas de desarrollo a 10 m. No son precisión de terreno ni IC de las diferencias.')

# E13: separar configuraciones, evaluaciones repetidas y pares únicos.
slug='e13-reconexion'
body=text(40,100,'Propuestas desde extremos y soporte de imagen; el GT se utiliza después para evaluar.',24)
body+=arrow('M392 264 H464',slug)+arrow('M816 264 H888',slug)+arrow('M1064 372 V448',slug)
body+=rect(40,168,352,204)+text(64,208,'6 configuraciones',28,600)+lines(64,256,['Distancia: 5/10/20 m','Ángulo: 20/40°','Soporte requerido ≥80 %'],24)
body+=rect(464,168,352,204)+text(488,208,'Evaluar pares',28,600)+lines(488,256,['54 evaluaciones','20 pares únicos','Repetidos entre variantes'],24)
body+=rect(888,168,352,204)+text(912,208,'Estados observados',28,600)+lines(912,256,['34 · misma componente','11 · orientación','9 · soporte insuficiente'],24)
body+=rect(888,448,352,120,'#fff4c7','#876a00')+text(912,488,'0 enlaces aceptados',28,600)+text(912,536,'Conservar sin reconexión',24)
body+=lines(40,464,['No se relajaron reglas tras ver los resultados.','Cero aceptaciones no significa que no existan cortes reales.'],24)
save(slug,'Reconexión: registrar también los rechazos','Seis configuraciones, 54 evaluaciones de 20 pares únicos y ningún enlace aceptado.',body,'Los recuentos incluyen repeticiones. La conectividad real requiere revisión independiente.')

# Mapa E14: dos redes reales sobre una misma extensión y contraste de imagen.
width,height=620,740
with rasterio.open(CAMPAIGN/'desarrollo_v1/dominio.tif') as domain:
    x0,y0,x1,y1=domain.bounds
cx,cy=(x0+x1)/2,(y0+y1)/2
dx,dy=x1-x0,y1-y0
if dx/dy<width/height:dx=dy*width/height
else:dy=dx*height/width
extent=[cx-dx/2,cy-dy/2,cx+dx/2,cy+dy/2]
metadata=json.loads((ROOT/'insumos/pleiades/tiles/metadata.json').read_text())
with rasterio.open(ROOT/'insumos/pleiades/C16_17_box-test.tif') as src:
    window=window_from_bounds(*extent,src.transform)
    raw=src.read([1,2,3],window=window,out_shape=(3,height,width),resampling=Resampling.bilinear).astype(float)
    valid=src.read_masks(1,window=window,out_shape=(height,width),resampling=Resampling.nearest)>0
lo=np.array(metadata['stretch_low'])[:,None,None]
hi=np.array(metadata['stretch_high'])[:,None,None]
rgb=np.moveaxis(np.clip((raw-lo)/(hi-lo),0,1)*255,0,-1).astype('uint8')
rgb=(rgb*.75+255*.25).astype('uint8');rgb[~valid]=[238,240,237]
_,_,wkb,attrs=read(CAMPAIGN/'desarrollo_v1/subzonas.gpkg',layer='subzonas',columns=['ambito'])
dev=next(g for g,name in zip(shapely.from_wkb(wkb),attrs[0]) if name=='desarrollo')
inside=geometry_mask([mapping(dev)],transform=from_bounds(*extent,width,height),out_shape=(height,width),invert=True)
rgb[~inside]=[250,250,247]
font_file='/System/Library/Fonts/Supplemental/Arial.ttf'
def font(n):return ImageFont.truetype(font_file,n)
def xy(x,y):return ((x-extent[0])/(extent[2]-extent[0])*width,(extent[3]-y)/(extent[3]-extent[1])*height)
im=Image.new('RGB',(1500,1080),'#fafaf7');draw=ImageDraw.Draw(im)
draw.text((60,24),'Redes vectoriales de desarrollo',font=font(36),fill='#143b62')
draw.text((60,76),'Misma extensión · propuestas extraídas de imagen; conexiones sin revisión experta',font=font(23),fill='#4c4c4d')
sources=[]
for prompt,offset,color,label in [('paths',80,'#245fd6','Paths · comparador'),('trails',800,'#087f8c','Trails · candidato')]:
    panel=Image.fromarray(rgb.copy());pd=ImageDraw.Draw(panel)
    path=BOOK/f'datos/redes/{prompt}.gpkg'
    meta,_,wkb,attrs=read(path,layer='aristas',columns=['length_m'],force_2d=True)
    if meta['crs']!='EPSG:32719':raise ValueError('CRS de red inesperado')
    for line in shapely.from_wkb(wkb):
        points=[xy(x,y) for x,y,*_ in line.coords]
        if len(points)>1:pd.line(points,fill=color,width=3)
    im.paste(panel,(offset,164));draw.rectangle((offset,164,offset+width,164+height),outline='#697a83',width=2)
    draw.text((offset,116),label,font=font(28),fill=color)
    ctl=json.loads((BOOK/f'datos/e14-{prompt}-control.json').read_text())
    desc=f'{ctl["components"]} componentes · {ctl["vector_length_m"]/1000:.3f} km'.replace('.',',')
    draw.text((offset,924),desc,font=font(23),fill='#313135')
    bar=1000/(extent[2]-extent[0])*width;draw.line((offset,978,offset+bar,978),fill='#313135',width=4)
    draw.text((offset,988),'1 km',font=font(20),fill='#313135')
    draw.text((offset+width-36,930),'N ↑',font=font(23),fill='#313135')
    sources.append({'archivo':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'capa':'aristas'})
draw.text((60,1036),'EPSG:32719 · RGB provisional · límites y longitudes del producto de desarrollo; no rutas validadas',font=font(21),fill='#4c4c4d')
im.save(BOOK/'images/ejemplos/redes-desarrollo.png')
record={'tipo':'mapa documental de geometrías reales; sin inferencia ni nuevas métricas','fuentes':sources,
        'imagen_base':'insumos/pleiades/C16_17_box-test.tif','rgb_provisional':True,
        'contraste':'p2–p98 global registrado','extent_epsg32719':extent,
        'seleccion':'Extensión completa del dominio de desarrollo; misma vista para ambas redes',
        'salida':'images/ejemplos/redes-desarrollo.png','generador':'herramientas/generar_cierre.py'}
(BOOK/'datos/figuras-cierre.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Tres diagramas de cierre y mapa real de redes generados.')
