"""Gráficos científicos de los recuentos y celdas de interseccion_desarrollo_v1."""
from pathlib import Path
import csv
import hashlib
import json

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont, ImageColor

BOOK = Path(__file__).resolve().parents[1]
DATA = BOOK.parent / 'outputs/interseccion_desarrollo_v1'
DEST = BOOK / 'images/resultados'
NAVY, MUTED = '#143b62', '#435d72'
COLORS = {0:'#edf3f5', 1:'#4668a4', 2:'#da661e', 3:'#007c70', 255:'#ffffff'}
LABELS = [(3,'Intersección'), (1,'Solo corredor'), (2,'Solo predicción')]


def text(x, y, value, size=28, color=NAVY, bold=False, anchor='lm'):
    name = 'Arial Bold.ttf' if bold else 'Arial.ttf'
    font = ImageFont.truetype(name, size)
    draw.text((x, y), value, fill=color, font=font, anchor=anchor)


def legend(y):
    for x, (code, label) in zip((35, 468, 920), LABELS):
        draw.rounded_rectangle((x,y-13,x+26,y+13),5,fill=COLORS[code])
        text(x+42, y, label, 29, bold=True)


def num(n):
    return f'{n:,}'.replace(',', '.')


def details(a, b):
    # Ventana de 300 × 220 m en una malla regular. Mostrar coincidencia común y extensión diferencial de paths.
    best = (-1, 0, 0)
    for y in range(0, a.shape[0]-439, 440):
        for x in range(0, a.shape[1]-599, 600):
            w = np.s_[y:y+440, x:x+600]
            if (a[w] == 255).any():
                continue
            score = min(int(np.sum((a[w] == 3) & (b[w] == 3))),
                        int(np.sum((a[w] == 0) & (b[w] == 2))),
                        int(np.sum((a[w] == 1) & (b[w] == 1))))
            if score > best[0]:
                best = score, y, x
    if best[0] <= 0:
        raise ValueError('Sin ventana válida')
    return best[1:]


if __name__ == '__main__':
    protocol = json.loads((DATA/'protocolo.json').read_text())
    for f, sha in protocol['sha256_salidas'].items():
        if hashlib.sha256((DATA/f).read_bytes()).hexdigest() != sha:
            raise ValueError(f)
    with (DATA/'global.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['fijada']=='1' and r['ancho_m']=='4']
    img = Image.new('RGB', (1340, 426), 'white')
    draw = ImageDraw.Draw(img)
    legend(36)
    max_union = max(int(r['union_px']) for r in rows)
    for row, y in zip(rows, (139, 293)):
        text(35, y-22, row['prompt'], 35, bold=True)
        score = f"{float(row['jaccard'])*100:.2f} %".replace('.', ',')
        text(35, y+24, score, 30, COLORS[3], True)
        x = 192
        for key, (code, _) in zip(('interseccion_px','solo_ref_px','solo_pred_px'), LABELS):
            n = int(row[key])
            width = n*1110/max_union
            draw.rectangle((x,y-40,x+width,y+40),fill=COLORS[code])
            text(x+width/2, y, num(n), 31, 'white', True, 'mm')
            x += width
        text(192,y+70,'Unión de '+num(int(row['union_px']))+' celdas',26,MUTED)
    img.save(DEST/'jaccard-union.png')
    layers = []
    for row in rows:
        with rasterio.open(DATA/f"cruce_{row['prompt']}.tif") as src:
            layers.append(src.read(1))
            transform = src.transform
    y, x = details(*layers)
    print('Fila, columna, esquina NO (EPSG:32719)',y,x,transform*(x,y))
    palette = np.zeros((256,3), dtype=np.uint8)
    for code, color in COLORS.items():
        palette[code] = ImageColor.getrgb(color)
    img = Image.new('RGB', (1340, 660), 'white')
    draw = ImageDraw.Draw(img)
    legend(37)
    for row, data, left in zip(rows, layers, (35,705)):
        text(left,103,row['prompt'],35,bold=True)
        draw.line((left+410,103,left+510,103),fill=NAVY,width=5)
        for dx in (410,510):
            draw.line((left+dx,95,left+dx,111),fill=NAVY,width=4)
        text(left+520,103,'50 m',27)
        img.paste(Image.fromarray(palette[data[y:y+440,x:x+600]]), (left, 142))
    east, north = transform*(x,y)
    text(35,622,f'Esquina NO   {east:g} m E  /  {north:.1f} m N     ·     UTM 19 S     ·     Norte arriba'.replace('.', ','),27,MUTED)
    img.save(DEST/'jaccard-detalle.png')
