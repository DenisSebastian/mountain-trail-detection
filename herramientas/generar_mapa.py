from pathlib import Path
import sqlite3
from shapely import wkb
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];B=R/'book-montain';c=sqlite3.connect(R/'outputs/optimizacion/zona_eval_20261126_v1/desarrollo_v1/subzonas.gpkg')
features=[]
for blob,name in c.execute('select geom,ambito from subzonas'):
 code=(blob[3]>>1)&7;offset=8+[0,32,48,48,64][code];features.append((name,wkb.loads(blob[offset:])))
x0=min(g.bounds[0] for _,g in features);y0=min(g.bounds[1] for _,g in features);x1=max(g.bounds[2] for _,g in features);y1=max(g.bounds[3] for _,g in features)
W,H=1280,1000;im=Image.new('RGB',(W,H),'#fafaf7');d=ImageDraw.Draw(im)
f='/System/Library/Fonts/Supplemental/Arial.ttf'
def font(n):return ImageFont.truetype(f,n)
scale=min(720/(x1-x0),700/(y1-y0))
def xy(x,y):return (int(80+(x-x0)*scale),int(840-(y-y0)*scale))
colors={'desarrollo':'#a6d7d3','reserva':'#ffe391','separacion':'#c7cbd0'}
for name,g in features:
 color=next((v for k,v in colors.items() if k in name),'#ccddee')
 for p in ([g] if g.geom_type=='Polygon' else g.geoms):
  d.polygon([xy(x,y) for x,y,*_ in p.exterior.coords],fill=color,outline='#313135',width=2)
  for ring in p.interiors:d.polygon([xy(x,y) for x,y,*_ in ring.coords],fill='#fafaf7')
d.text((40,24),'Desarrollo, reserva propuesta y separación',font=font(34),fill='#143b62')
d.text((40,72),'Geometrías reales de desarrollo_v1/subzonas.gpkg · EPSG:32719',font=font(23),fill='#4c4c4d')
for i,(label,color,detail) in enumerate([('Desarrollo','#a6d7d3','84 tiles · 11,854 km²'),('Reserva propuesta','#ffe391','36 tiles · 4,473 km²'),('Separación excluida','#c7cbd0','1,564 km²; no se evalúa')]):
 y=160+i*152;d.rectangle((850,y,882,y+32),fill=color,outline='#313135');d.text((900,y),label,font=font(24),fill='#313135');d.text((850,y+44),detail,font=font(22),fill='#313135');d.text((850,y+80),['Comparar parámetros','Evaluación posterior','Evitar huellas compartidas'][i],font=font(22),fill='#4c4c4d')
d.text((850,620),'N',font=font(28),fill='#143b62');d.line((864,716,864,664),fill='#143b62',width=4);d.polygon([(864,644),(856,664),(872,664)],fill='#143b62')
bar=1000*scale;d.line((80,892,80+bar,892),fill='#143b62',width=5);d.text((80,908),'1 km',font=font(22),fill='#313135')
d.text((40,956),'Áreas geométricas, no suma de tiles. Reserva: función experimental; revisión y anotación pendientes.',font=font(22),fill='#313135')
im.save(B/'images/ejemplos/particion-real.png');print([n for n,g in features])
