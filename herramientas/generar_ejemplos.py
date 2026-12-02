"""Genera láminas documentales desde productos existentes; no ejecuta SAM ni métricas."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
from skimage.morphology import skeletonize
R=Path(__file__).resolve().parents[2]; B=R/'book-montain'; C=R/'outputs/optimizacion/zona_eval_20261126_v1'; O=B/'images/ejemplos';O.mkdir(exist_ok=True)
def font(n):
 for f in ['/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Helvetica.ttc']:
  if Path(f).exists():return ImageFont.truetype(f,n)
 return ImageFont.load_default()
def sheet(name,panels,notes):
 w=420; h=420; canvas=Image.new('RGB',(w*len(panels),h+160),'#fafaf7');d=ImageDraw.Draw(canvas)
 for i,(title,img) in enumerate(panels):
  d.text((i*w+16,16),title,font=font(22),fill='#143b62');canvas.paste(img.resize((w-32,h-32),Image.Resampling.NEAREST),(i*w+16,64))
 for j,line in enumerate(notes):d.text((16,h+52+j*28),line,font=font(18),fill='#313135')
 canvas.save(O/name)
def overlay(rgb,mask,color=(255,204,0)):
 a=rgb.copy();a[mask]=(0.45*a[mask]+0.55*np.array(color)).astype('uint8');return Image.fromarray(a)
rows=list(csv.DictReader((C/'desarrollo_v1/manifest_desarrollo.csv').open())); selected=None;size=256
with rasterio.open(C/'desarrollo_v1/dominio.tif') as domain:
 for row in rows:
  name=row['filename'];maskfile=C/'E04_mascara_030_trails_v1/inferencia'/(Path(name).stem+'_p00_mask.tif')
  if not maskfile.exists():continue
  with rasterio.open(maskfile) as src:
   a=src.read(1);bounds_tile=src.bounds
  with rasterio.open(C/'E03_prompts_v1/inferencia'/(Path(name).stem+'_p01_mask.tif')) as src:z=src.read(1)
  valid=domain.read(1,window=from_bounds(*bounds_tile,transform=domain.transform),out_shape=a.shape,boundless=True,fill_value=255)!=255
  diff=(a==1)&(z==0)&valid
  for yy in range(0,1008-size+1,64):
   for xx in range(0,1008-size+1,64):
    if not valid[yy:yy+size,xx:xx+size].all():continue
    score=int(diff[yy:yy+size,xx:xx+size].sum())
    if selected is None or score>selected[0]:selected=(score,row,xx,yy)
_,row,x,y=selected;name=row['filename']
rgb=np.array(Image.open(R/'insumos/pleiades/tiles'/name).convert('RGB'))[y:y+size,x:x+size]
arrays=[];sources=[]
for v,folder,prompt in [('0,30','E04_mascara_030_trails_v1/inferencia','p00'),('0,50','E03_prompts_v1/inferencia','p01'),('0,70','E04_mascara_070_trails_v1/inferencia','p00')]:
 p=C/folder/(Path(name).stem+'_'+prompt+'_mask.tif')
 with rasterio.open(p) as s:a=s.read(1)[y:y+size,x:x+size];transform=s.transform
 arrays.append((v,a==1));sources.append(str(p.relative_to(R)))
px=int(row['pixel_x'])+x;py=int(row['pixel_y'])+y
left=355892+px*.5;top=6317961.5-py*.5;bounds=[left,top-size*.5,left+size*.5,top]
notes=[f'Caso diagnóstico: {name}; ventana de 128 × 128 m. Mismo encuadre en los cuatro paneles.','Amarillo: máscara propuesta. RGB provisional. Selección por diferencia 0,30 frente a 0,50; no muestra representativa.']
sheet('mascaras-pareadas.png',[('Imagen de entrada',Image.fromarray(rgb))]+[(f'Máscara {v}',overlay(rgb,a)) for v,a in arrays],notes)
# Elegir un segundo caso con máscara y eje presentes para comparar representación.
second=None
with rasterio.open(C/'desarrollo_v1/dominio.tif') as dom, rasterio.open(C/'E06_resolucion_v1/evaluacion/trails_r200/eje.tif') as axis:
 for rr in rows:
  nn=rr['filename'];pp=C/'E03_prompts_v1/inferencia'/(Path(nn).stem+'_p01_mask.tif')
  with rasterio.open(pp) as ss:aa=ss.read(1);bb=ss.bounds
  vv=dom.read(1,window=from_bounds(*bb,transform=dom.transform),out_shape=aa.shape,boundless=True,fill_value=255)!=255
  ee=axis.read(1,window=from_bounds(*bb,transform=axis.transform),out_shape=aa.shape,boundless=True,fill_value=255)==1
  for yy in range(0,1008-size+1,64):
   for xx in range(0,1008-size+1,64):
    mm=aa[yy:yy+size,xx:xx+size]==1
    if not vv[yy:yy+size,xx:xx+size].all() or not 100 < mm.sum() < 12000:continue
    score=int(ee[yy:yy+size,xx:xx+size].sum())
    if second is None or score>second[0]:second=(score,rr,xx,yy,mm.copy())
_,rr,xx,yy,mask_second=second
rgb=np.array(Image.open(R/'insumos/pleiades/tiles'/rr['filename']).convert('RGB'))[yy:yy+size,xx:xx+size]
px2=int(rr['pixel_x'])+xx;py2=int(rr['pixel_y'])+yy;left=355892+px2*.5;top=6317961.5-py2*.5
bounds2=[left,top-size*.5,left+size*.5,top]
with rasterio.open(C/'E03_prompts_validacion_v2/trails/mascara_desarrollo.tif') as ds:
 mask_second=ds.read(1,window=from_bounds(*bounds2,transform=ds.transform),out_shape=(size,size),resampling=Resampling.nearest,boundless=True,fill_value=255)==1
# Dos ejes de evaluación realmente almacenados, sin recalcular la geometría.
ejes=[]
for label,path in [('Eje 2 m · sin limpieza',C/'E06_resolucion_v1/evaluacion/trails_r200/eje.tif'),('Eje 0,5 m · sin limpieza',C/'E06_resolucion_v1/evaluacion/trails_r050/eje.tif')]:
 with rasterio.open(path) as s:
  a=s.read(1,window=from_bounds(*bounds2,transform=s.transform),out_shape=(size,size),resampling=Resampling.nearest,boundless=True,fill_value=255)
 ejes.append((label,overlay(rgb,a==1,(32,178,170))))
sheet('mascara-y-eje.png',[('Imagen',Image.fromarray(rgb)),('Máscara · umbral 0,50',overlay(rgb,mask_second))]+ejes,[f'Misma ventana de 128 × 128 m. Ejes tomados de productos existentes; ampliación por vecino más cercano.','Ambos ejes proceden de E06 sin cierre ni filtro: sólo cambia su resolución de representación.'])
# Prompts: mismos mosaicos recortados y umbrales, cambiando sólo el concepto.
prompt_panels=[('Imagen',Image.fromarray(rgb))]
for prompt in ['paths','trails']:
 with rasterio.open(C/f'E03_prompts_validacion_v2/{prompt}/mascara_desarrollo.tif') as ds:
  mm=ds.read(1,window=from_bounds(*bounds2,transform=ds.transform),out_shape=(size,size),resampling=Resampling.nearest,boundless=True,fill_value=255)==1
 prompt_panels.append((prompt,overlay(rgb,mm)))
sheet('prompts-pareados.png',prompt_panels,['Ejemplo real en la misma ventana de desarrollo; confianza 0,20 y máscara 0,50.','Se comparan mosaicos conservados de cada prompt. Propuestas en amarillo, sin adjudicación de verdad.'])
confidence_panels=[('Imagen',Image.fromarray(rgb))]
for confidence in ['020','035','050']:
 with rasterio.open(R/f'outputs/sam3_zona_confianza/c{confidence}'/(Path(rr['filename']).stem+'_p00_mask.tif')) as ds:
  mm=ds.read(1)[yy:yy+size,xx:xx+size]==1
 confidence_panels.append(('Confianza '+{'020':'0,20','035':'0,35','050':'0,50'}[confidence],overlay(rgb,mm)))
sheet('confianza-pareada.png',confidence_panels,['Antecedente real de paths: mismo tile y ventana, máscara 0,50; sólo cambia confianza.','Comparación diagnóstica; no estima precisión ni representa una muestra probabilística.'])
# Didáctica sintética para mostrar operaciones morfológicas, sin confundir con datos reales.
a=np.zeros((160,160),bool);a[25:135,72:86]=True;a[74:80,72:86]=False;a[40:52,25:35]=True
closed=ndimage.binary_closing(a,iterations=3);sk=skeletonize(closed);labels,n=ndimage.label(sk,np.ones((3,3)));sizes=np.bincount(labels.ravel());sizes[0]=0;clean=sk&(sizes[labels]>=20)
def binary(a):
 z=np.full((*a.shape,3),248,np.uint8);z[a]=[20,59,98];return Image.fromarray(z)
sheet('operaciones-sinteticas.png',[(k,binary(a)) for k,a in [('Máscara',a),('Cierre',closed),('Esqueleto',sk),('Filtro de componentes',clean)]],['Ejemplo sintético didáctico: el cierre ilustra una interrupción pequeña; el filtro elimina un componente aislado.','Parámetros elegidos para hacer visible la operación. No son una corrida ni una medición del proyecto.'])
manifest={'tipo':'láminas documentales; sin nueva inferencia o evaluación','tile':name,'ventana_tile_px':[x,y,size,size],'bounds_epsg32719':bounds,'seleccion':'Máxima diferencia de píxeles 0,30 vs 0,50, buscando ventanas de 256 px con zancada 64; restringida a ventanas completamente válidas de desarrollo; sin usar GT','fuentes_mascaras':sources,'caso_ejes':{'tile':rr['filename'],'ventana_tile_px':[xx,yy,size,size],'bounds_epsg32719':bounds2,'seleccion':'Mayor presencia de eje en ventana válida con máscara no saturada; caso diagnóstico'},'productos':['images/ejemplos/mascaras-pareadas.png','images/ejemplos/mascara-y-eje.png','images/ejemplos/operaciones-sinteticas.png','images/ejemplos/prompts-pareados.png','images/ejemplos/confianza-pareada.png']}
(B/'datos/ejemplos-visuales.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print(json.dumps(manifest,ensure_ascii=False))
