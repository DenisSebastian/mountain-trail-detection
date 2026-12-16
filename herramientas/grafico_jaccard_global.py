"""Dibuja el solape global del par principal directamente desde los conteos."""
import csv
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
DATA = BOOK.parent/'outputs/jaccard_compuesto_v1/global.csv'
with DATA.open() as f:
    rows = {(r['operacion'],r['conceptos']):r for r in csv.DictReader(f) if r['ancho_total_m']=='4'}
labels = [('AND','trails + paths','Ambos (AND)'), ('individual','trails','trails'),
          ('individual','paths','paths'), ('OR','trails + paths','Cualquiera (OR)')]
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 280" role="img" aria-labelledby="title desc">
<title id="title">Jaccard global de las máscaras de trails y paths</title>
<desc id="desc">Las dos máscaras coincidentes tienen el mayor porcentaje, muy cerca de trails.</desc>
<rect width="820" height="280" fill="white"/>
<g font-family="Arial, sans-serif" font-size="17" fill="#143b62">
<text x="12" y="25" font-weight="bold">Máscara</text>
<text x="177" y="25" font-weight="bold">Jaccard global · corredor supuesto de 4 m</text>''']
for n in range(0,26,5):
    x=177+20*n
    parts.append(f'<path d="M{x} 41V239" stroke="#d6e3e9"/><text x="{x}" y="263" text-anchor="middle" fill="#465660">{n} %</text>')
for k,(op,names,label) in enumerate(labels):
    row=rows[op,names]
    j=100*int(row['interseccion_px'])/int(row['union_px'])
    y=64+50*k
    color=('#007970','#28577c','#537694','#537694')[k]
    parts.append(f'<text x="12" y="{y+6}">{label}</text><rect x="177" y="{y-12}" width="{20*j:.3f}" height="24" fill="{color}"/>')
    score=f'{j:.2f}'.replace('.',',')
    parts.append(f'<text x="792" y="{y+6}" text-anchor="end" font-weight="bold">{score} %</text>')
parts.append('</g></svg>')
(BOOK/'images/resultados/jaccard-global.svg').write_text('\n'.join(parts)+'\n')
