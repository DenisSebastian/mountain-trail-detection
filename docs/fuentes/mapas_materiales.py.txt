"""Mapas documentales EPSG:32719 y visor local de materiales. No modifica insumos.
Ejecutar desde raíz: python/.venv/bin/python book-montain/herramientas/mapas_materiales.py --material all
"""
from pathlib import Path
import argparse,base64,csv,hashlib,json,math
from collections import Counter
from html import escape
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import transform_geom, reproject
from rasterio.transform import from_bounds
from shapely.geometry import shape,mapping,box
from shapely import from_wkb
from pyogrio.raw import read
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];B=ROOT/'book-montain';OUT=B/'images/materiales/mapas';OUT.mkdir(parents=True,exist_ok=True)
P=argparse.ArgumentParser();P.add_argument('--material',choices=['all','pleiades','gnss','osm','zona'],default='all');args=P.parse_args()
CRS='EPSG:32719';W,H=1000,800;FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
def font(n):return ImageFont.truetype(FONT,n) if Path(FONT).exists() else ImageFont.load_default()
def lines(g):
 if g.is_empty:return
 if g.geom_type in ('LineString','LinearRing'):yield list(g.coords)
 elif g.geom_type=='Polygon':
  yield list(g.exterior.coords)
  for r in g.interiors:yield list(r.coords)
 elif hasattr(g,'geoms'):
  for a in g.geoms:yield from lines(a)
def load(path,columns=None,layer=None):
 m,ids,geometry,attrs=read(str(ROOT/path),columns=columns or [],layer=layer,force_2d=True)
 gs=[]
 for wkb in geometry:
  g=from_wkb(wkb)
  if m['crs']!=CRS:g=shape(transform_geom(m['crs'],CRS,mapping(g),precision=-1))
  gs.append(g)
 return gs,attrs,m
zone=load('insumos/shapes/zona_eval.shp')[0][0];test=load('insumos/shapes/box-test.shp')[0][0]
osm,attrs,_=load('insumos/shapes/osm_red_vial.gpkg',['highway']);types=attrs[0]
axes,_,_=load('outputs/gt_gnss/gnss_ejes.shp')
basins,ba,_=load('insumos/cuencas/cuencas_zpec.gpkg',['ZPEC'],layer='cuencas')
sub,sa,_=load('outputs/optimizacion/zona_eval_20261126_v1/desarrollo_v1/subzonas.gpkg',['ambito'],layer='subzonas')
with rasterio.open(ROOT/'insumos/pleiades/C16_17_box-test.tif') as src:
 bounds=tuple(src.bounds);rgb16=src.read([1,2,3],out_shape=(3,H,W),resampling=Resampling.bilinear);valid=src.dataset_mask(out_shape=(H,W),resampling=Resampling.nearest)>0
meta=json.loads((ROOT/'insumos/pleiades/tiles/metadata.json').read_text());lo=np.array(meta['stretch_low'])[:,None,None];hi=np.array(meta['stretch_high'])[:,None,None]
rgb=np.moveaxis(np.clip((rgb16.astype(float)-lo)/(hi-lo),0,1)*255,0,-1).astype('uint8');rgb[~valid]=[244,244,244]
base=Image.fromarray(rgb);base.save(OUT/'base-pleiades.png')
washed=Image.blend(base,Image.new('RGB',(W,H),'white'),.72)
with rasterio.open(ROOT/'outputs/gt_gnss/gnss_atletas_total.tif') as src:
 density=np.zeros((H,W),dtype=np.uint16)
 reproject(source=rasterio.band(src,1),destination=density,src_transform=src.transform,src_crs=src.crs,dst_transform=from_bounds(*bounds,W,H),dst_crs=CRS,resampling=Resampling.max)
colors=['#c7e9e7','#80c9c0','#35a79a','#1c7288','#143b62'];labels=['1–2 atletas','3–5 atletas','6–10 atletas','11–20 atletas','21 o más atletas']
idx=np.digitize(density,[1,3,6,11,21]);rgba=np.zeros((H,W,4),np.uint8)
for k,col in enumerate(colors,1):
 color=tuple(bytes.fromhex(col[1:]));rgba[idx==k]=(*color,255)
rgba[~valid]=0;density_img=Image.fromarray(rgba);density_img.save(OUT/'densidad-gnss.png')
with rasterio.open(ROOT/'insumos/pleiades/C16_17.tif') as src:source_bounds=tuple(src.bounds)
def fitted(b):
 x0,y0,x1,y1=b;cx=(x0+x1)/2;cy=(y0+y1)/2;dx=(x1-x0)*1.08;dy=(y1-y0)*1.08
 if dx/dy<W/H:dx=dy*W/H
 else:dy=dx*H/W
 return cx-dx/2,cy-dy/2,cx+dx/2,cy+dy/2
def xy(x,y,bounds):
 x0,y0,x1,y1=bounds;return ((x-x0)/(x1-x0)*W,(y1-y)/(y1-y0)*H)
def drawgeom(im,g,color,width=2,bnd=None,fill=None):
 bnd=bnd or bounds;d=ImageDraw.Draw(im)
 if fill and g.geom_type in ('Polygon','MultiPolygon'):
  for pg in [g] if g.geom_type=='Polygon' else g.geoms:
   d.polygon([xy(x,y,bnd) for x,y,*_ in pg.exterior.coords],fill=fill)
   for ring in pg.interiors:d.polygon([xy(x,y,bnd) for x,y,*_ in ring.coords],fill='#f2f5f5')
 for line in lines(g):d.line([xy(x,y,bnd) for x,y,*_ in line],fill=color,width=width)
def osmgroup(t):
 if t in ['path','footway']:return 'Senderos: path / footway','#087f8c'
 if t=='track':return 'Huellas: track','#bd7000'
 if t=='tertiary':return 'Vía tertiary','#a54240'
 return 'Calles y servicio','#5868a0'
def frame(title,subtitle,mapim,bnd,legend,notes,out):
 im=Image.new('RGB',(1500,1200),'#fafaf7');d=ImageDraw.Draw(im);d.text((60,28),title,font=font(34),fill='#143b62');d.text((60,80),subtitle,font=font(23),fill='#4c4c4d')
 im.paste(mapim,(90,160));d.rectangle((90,160,1090,960),outline='#697a83',width=2)
 x0,y0,x1,y1=bnd
 for frac in (0,.25,.5,.75,1):
  xp=90+int(frac*W);yp=160+int(frac*H)
  d.line((xp,960,xp,970),fill='#697a83',width=2);d.text((xp-24,980),f'{(x0+frac*(x1-x0))/1000:.1f}',font=font(18),fill='#313135')
  d.line((80,yp,90,yp),fill='#697a83',width=2);d.text((8,yp-10),f'{(y1-frac*(y1-y0))/1000:.1f}',font=font(17),fill='#313135')
 d.text((480,1010),'Este UTM (km)',font=font(20),fill='#313135');d.text((16,124),'Norte UTM (km)',font=font(18),fill='#313135')
 d.text((1140,164),'Leyenda',font=font(27),fill='#143b62')
 for i,(color,label,kind) in enumerate(legend):
  yy=220+i*58
  if kind=='area':d.rectangle((1140,yy,1170,yy+22),fill=color,outline=color)
  else:d.line((1140,yy+12,1170,yy+12),fill=color,width=4)
  d.text((1182,yy-2),label,font=font(18),fill='#313135')
 d.text((1192,780),'N',font=font(26),fill='#143b62');d.line((1205,866,1205,824),fill='#143b62',width=4);d.polygon([(1205,804),(1197,824),(1213,824)],fill='#143b62')
 length=2000 if x1-x0<20000 else 10000;pixels=length/(x1-x0)*W;d.line((90,1060,90+pixels,1060),fill='#143b62',width=5);d.text((90,1074),f'{length//1000} km · EPSG:32719',font=font(20),fill='#313135')
 for i,n in enumerate(notes):d.text((60,1122+i*28),n,font=font(19),fill='#313135')
 im.save(OUT/out)
# Mapas por material, con leyendas específicas.
if args.material in ['all','pleiades']:
 im=base.copy();drawgeom(im,zone,'#245fd6',4);frame('Pléiades · imagen y dominio de evaluación','Recorte box-test · celda TIFF 0,5 m; detalle efectivo sin confirmar · bandas provisionales',im,bounds,[('#245fd6','zona_eval','line'),('#697a83','Marco: recorte raster','line'),('#f4f4f4','NoData, si aparece','area')],['El mapa muestra el recorte utilizado, no toda la extensión del raster original. Contraste global p2–p98.','No interpreta transitabilidad. Fecha efectiva de cada sector y orden RGB pendientes de confirmación.'],'pleiades.png')
if args.material in ['all','gnss']:
 im=washed.convert('RGBA');im.alpha_composite(density_img);im=im.convert('RGB')
 for g in axes:drawgeom(im,g,'#aa2c70',1)
 drawgeom(im,zone,'#245fd6',3)
 frame('GNSS · densidad de uso y eje derivado','Conteo de atletas distintos por celda fuente de 2 m · misma extensión que Pléiades',im,bounds,[(c,l,'area') for c,l in zip(colors,labels)]+[('#aa2c70','Eje GNSS derivado','line'),('#245fd6','zona_eval','line')],['Color más oscuro: mayor número de atletas registrados, no más rutas ni mejor calidad cartográfica.','Mapa de producto derivado tras filtrado; reducción por máximo conserva picos. Sin identificadores personales.'],'gnss.png')
if args.material in ['all','osm']:
 # Contorno distinto de track para no confundir leyenda.
 im=washed.copy()
 for g,t in zip(osm,types):drawgeom(im,g.intersection(box(*bounds)),osmgroup(t)[1],3)
 drawgeom(im,zone,'#245fd6',4)
 frame('OpenStreetMap · clases cartográficas disponibles','Extracto local reproyectado a EPSG:32719; se muestra su intersección con el recorte',im,bounds,[('#087f8c','path / footway','line'),('#bd7000','track','line'),('#5868a0','Calles y servicio','line'),('#a54240','tertiary','line'),('#245fd6','zona_eval','line')],['Las clases proceden de highway; no se filtró el GT para conservar sólo senderos. Las ausencias no prueban inexistencia.','Datos: © OpenStreetMap contributors; extracto local sin fecha de descarga confirmada. Fondo: Pléiades aclarada.'],'osm.png')
if args.material in ['all','zona']:
 union=box(*source_bounds)
 for g in basins:union=union.union(g)
 context=fitted(union.bounds);im=Image.new('RGB',(W,H),'#f2f5f5');basincolors=['#d1e7df','#e4e1ca','#d7dff0','#ecd8ce','#dbd4e8']
 for g,color,zz in zip(basins,basincolors,ba[0]):
  drawgeom(im,g,'#84958e',1,context,fill=color)
  cx,cy=xy(g.representative_point().x,g.representative_point().y,context);ImageDraw.Draw(im).text((cx,cy),str(zz),font=font(21),fill='#313135')
 drawgeom(im,box(*source_bounds),'#697a83',4,context);drawgeom(im,test,'#343434',4,context);drawgeom(im,zone,'#245fd6',5,context)
 legend=[('#697a83','Rectángulo raster origen','line'),('#343434','box-test','line'),('#245fd6','zona_eval','line')]+[(col,'Cuenca ZPEC '+str(z),'area') for col,z in zip(basincolors,ba[0])]
 frame('Área de estudio · contexto de coberturas','Cuencas candidatas ZPEC, extensión rectangular de Pléiades, box-test y zona_eval',im,context,legend,['El marco gris representa extensión rectangular del raster, no todos sus píxeles válidos.','Escala más amplia que los otros mapas. Las cuencas son candidatas y no equivalen al dominio actual de evaluación.'],'zona.png')
# Visor local: imagen incrustada, vectores reales simplificados sólo para dibujo.
def svgpath(g):
 chunks=[]
 for l in lines(g):
  pts=[xy(x,y,bounds) for x,y,*_ in l];chunks.append('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts))
 return ' '.join(chunks)
def vector(g,color,width=2):return f'<path d="{svgpath(g.intersection(box(*bounds)).simplify(2,preserve_topology=True))}" fill="none" stroke="{color}" stroke-width="{width}" vector-effect="non-scaling-stroke"/>'
def pngdata(path):return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
svg=f'<svg id="mapa" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Mapa local de materiales; zoom y capas"><g id="world"><image id="sat" href="{pngdata(OUT/"base-pleiades.png")}" width="1000" height="800"/><g id="density"><image href="{pngdata(OUT/"densidad-gnss.png")}" width="1000" height="800"/></g><g id="axes">'+''.join(vector(g,'#aa2c70',1) for g in axes)+'</g><g id="osm">'+''.join(vector(g,osmgroup(t)[1],2) for g,t in zip(osm,types))+'</g><g id="parts">'
for g,name in zip(sub,sa[0]):
 col={'desarrollo':'#20b2aa','reserva_propuesta':'#ffcc00','separacion':'#8b9199'}[name];svg+=f'<path d="{svgpath(g)} Z" fill="{col}" fill-opacity=".25" stroke="{col}" stroke-width="2" vector-effect="non-scaling-stroke"/>'
svg+='</g><g id="limits">'+vector(zone,'#245fd6',3)+vector(test,'#313135',2)+'</g></g></svg>'
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Materiales · visor espacial local</title><style>body{font:16px/1.5 Arial,sans-serif;background:#fafaf7;color:#313135;margin:0}header,aside{padding:16px 24px}h1{font-size:24px;color:#143b62;margin:0 0 8px}main{display:grid;grid-template-columns:minmax(0,1fr) 320px}#canvas{overflow:hidden;border:1px solid #ccd4da;background:#eee}svg{display:block;width:100%;touch-action:none;cursor:grab}aside{background:white}label{display:block;margin:8px 0}button,a{font-size:16px;margin:4px;padding:8px;color:#143b62}section{margin-top:20px}.sw{display:inline-block;width:20px;height:14px;margin-right:8px;vertical-align:middle}.sw.line{height:0;border-top:3px solid var(--c)}.sw.area{background:var(--c)}#roles p{font-size:15px;line-height:1.45;margin:8px 0}#legend>div{margin:6px 0}#status{min-height:28px}footer{padding:12px 24px;font-size:14px}@media(max-width:800px){main{grid-template-columns:1fr}aside{padding:12px}label{display:inline-block;margin:4px 10px}}</style></head><body><header><h1>Materiales · visor espacial local</h1><div>La misma extensión para comparar capas. Rueda para zoom; arrastre para desplazar.</div></header><main><div id="canvas">'''+svg+'''</div><aside><strong>Capas</strong><label><input type="checkbox" data-layer="sat" checked>Pléiades</label><label><input type="checkbox" data-layer="density">Atletas GNSS</label><label><input type="checkbox" data-layer="axes">Ejes GNSS derivados</label><label><input type="checkbox" data-layer="osm">OpenStreetMap</label><label><input type="checkbox" data-layer="parts">Sectores del experimento</label><label><input type="checkbox" data-layer="limits" checked>Límites de estudio</label><button id="plus">Acercar +</button><button id="minus">Alejar −</button><button id="reset">Restablecer</button><section id="legend"></section><section id="roles" hidden><strong>Función de los sectores</strong><p><b>Desarrollo:</b> comparar parámetros; no entrenar pesos.</p><p><b>Reserva propuesta:</b> evaluación posterior; sin métricas de campaña ni anotación experta completa.</p><p><b>Separación:</b> superficie excluida para evitar huellas compartidas.</p><p>Son usos experimentales, no categorías de terreno o conservación. La exploración previa limita la independencia de la reserva.</p></section><section><strong>Lectura espacial</strong><div id="status">Mueva el cursor sobre el mapa para ver coordenadas.</div><div>Las coordenadas son UTM 19S (m). La escala cambia al acercar.</div><div id="scale"></div></section></aside></main><footer>Visualización documental; no recalcula inferencia ni métricas. Sin servicios externos. RGB provisional. Celda TIFF: 0,5 m; productos MS en índices: 2 m. Resolución efectiva y fusión sin confirmar. Datos OSM: © OpenStreetMap contributors. La densidad es un derivado filtrado, no una muestra de todos los usuarios.</footer><script>'''+f'const bounds={json.dumps(bounds)}, colors={json.dumps(colors)}, bins={json.dumps(labels,ensure_ascii=False)};'+'''
const svg=document.querySelector('svg'),world=document.querySelector('#world');let z=1,dx=0,dy=0,drag=null;
function render(){world.setAttribute('transform',`translate(${dx} ${dy}) scale(${z})`);document.querySelector('#scale').textContent=`Ancho del visor: ${Math.round((bounds[2]-bounds[0])/z)} m`;}
function zoom(k){const nz=Math.min(12,Math.max(.6,z*k));dx=500-(500-dx)*nz/z;dy=400-(400-dy)*nz/z;z=nz;render();}
document.querySelector('#plus').onclick=()=>zoom(1.3);document.querySelector('#minus').onclick=()=>zoom(1/1.3);document.querySelector('#reset').onclick=()=>{z=1;dx=dy=0;render()};
svg.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY<0?1.15:1/1.15)},{passive:false});
svg.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,dx,dy];svg.setPointerCapture(e.pointerId)});svg.addEventListener('pointerup',()=>drag=null);svg.addEventListener('pointercancel',()=>drag=null);
svg.addEventListener('pointermove',e=>{const r=svg.getBoundingClientRect(),sx=1000/r.width,sy=800/r.height;if(drag){dx=drag[2]+(e.clientX-drag[0])*sx;dy=drag[3]+(e.clientY-drag[1])*sy;render()}const x=((e.clientX-r.left)*sx-dx)/z,y=((e.clientY-r.top)*sy-dy)/z;document.querySelector('#status').textContent=`E ${Math.round(bounds[0]+x/1000*(bounds[2]-bounds[0]))} · N ${Math.round(bounds[3]-y/800*(bounds[3]-bounds[1]))} m`;});
const items=[['#245fd6','Contorno zona_eval','line'],['#313135','Marco box-test','line'],['#aa2c70','Eje GNSS derivado','line'],['#087f8c','OSM path / footway','line'],['#bd7000','OSM track','line'],['#5868a0','OSM calles y servicio','line'],['#a54240','OSM tertiary','line']];
function layers(){document.querySelectorAll('[data-layer]').forEach(c=>document.getElementById(c.dataset.layer).style.display=c.checked?'':'none');let legend='<strong>Leyenda de capas activas</strong>';const on=id=>document.querySelector(`[data-layer="${id}"]`).checked;let show=[];if(on('limits'))show.push(...items.slice(0,2));if(on('axes'))show.push(items[2]);if(on('osm'))show.push(...items.slice(3));if(on('density'))show.push(...colors.map((c,i)=>[c,bins[i]+'/celda fuente','area']));if(on('parts'))show.push(['#20b2aa','Desarrollo · comparar','area'],['#ffcc00','Reserva · evaluar después','area'],['#8b9199','Separación · excluir','area']);document.querySelector('#legend').innerHTML=legend+show.map(([c,t,k])=>`<div><span class="sw ${k}" style="--c:${c}"></span>${t}</div>`).join('');document.querySelector('#roles').hidden=!on('parts');}
const initial=new URLSearchParams(location.search).get('material');document.querySelectorAll('[data-layer]').forEach(c=>{if(['density','axes'].includes(c.dataset.layer))c.checked=initial==='gnss';if(c.dataset.layer==='osm')c.checked=initial==='osm';if(c.dataset.layer==='parts')c.checked=initial==='zona';c.onchange=layers});layers();render();
</script></body></html>'''
(OUT/'visor.html').write_text(html)
report={'crs':CRS,'extent_comun':bounds,'pixel_visualizacion_m':[(bounds[2]-bounds[0])/W,(bounds[3]-bounds[1])/H],'contraste':{'metodo':'p2-p98 global registrado','limites_bajos':meta['stretch_low'],'limites_altos':meta['stretch_high'],'rgb_provisional':True,'pixel_archivo_m':[.5,.5],'muestreo_MS_indices_m':[2.,2.],'resolucion_efectiva_m':None,'pansharpening_verificado':False},'gnss':{'fuente':'outputs/gt_gnss/gnss_atletas_total.tif','agregacion_visual':'máximo al reducir a 1000×800; valores de atletas por celda fuente de 2m','clases':labels,'ejes':'outputs/gt_gnss/gnss_ejes.shp'},'osm':{'fuente':'insumos/shapes/osm_red_vial.gpkg','entidades_fuente':len(osm),'clases_fuente':dict(Counter(map(str,types))),'entidades_que_intersectan_box_test':sum(g.intersects(box(*bounds)) for g in osm),'nota':'clases cartográficas, no revisión de terreno; se recorta para dibujo'},'zona':{'fuente':'insumos/cuencas/cuencas_zpec.gpkg','capa':'cuencas','raster_original_extension_rectangular':source_bounds},'geometria_visores':'Vectores recortados al marco y simplificados a 2 m sólo para dibujo; no modifica fuentes.','sin_identificadores_atleta':True,'generador':'herramientas/mapas_materiales.py','convencion_leyenda':{'zona_eval':'Contorno azul #245fd6','linea':'Capa lineal o límite','area':'Conteo raster o sector coloreado','desarrollo':'Comparación de parámetros','reserva_propuesta':'Evaluación posterior, pendiente de revisión y anotación','separacion':'Exclusión por regla de huellas; no área protegida'},'salidas':[str(p.relative_to(B)) for p in OUT.glob('*') if p.suffix in ['.png','.html']]}
(B/'datos/mapas-materiales.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in report.items() if k in ['crs','pixel_visualizacion_m','osm','salidas']},ensure_ascii=False))
