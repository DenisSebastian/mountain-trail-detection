"""Contrasta grillas TIFF, índices del proveedor y afirmaciones de resolución.

No modifica imágenes ni calcula métricas. Las huellas de metadatos no son hashes
del contenido de píxeles de los TIFF. Ejecutar con python/.venv/bin/python.
"""
from pathlib import Path
from html.parser import HTMLParser
import argparse
import hashlib
import json
import re
import sys

import rasterio

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / 'book-montain'
REPORT = BOOK / 'datos/auditoria-resolucion.json'
TABLE = BOOK / 'materiales/_ficha-pleiades.qmd'
E06 = 'outputs/optimizacion/zona_eval_20261126_v1/E06_resolucion_v1/evaluacion'
RASTERS = {
    'insumos/pleiades/C16_17.tif': .5,
    'insumos/pleiades/C16_17_box-test.tif': .5,
    'outputs/gt_gnss/gnss_atletas_total.tif': 2.,
    **{f'{E06}/{prompt}_r{code}/eje.tif': resolution
       for prompt in ['paths', 'trails']
       for code, resolution in [('050', .5), ('100', 1.), ('200', 2.)]},
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class IndexText(HTMLParser):
    """Lee texto del índice sin ejecutar ni incluir script/CSS."""
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in {'script', 'style'}:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(' '.join(data.split()))

    def field(self, name):
        if name not in self.parts:
            raise ValueError(f'Índice sin campo {name}')
        return self.parts[self.parts.index(name) + 1]


def collect():
    rasters, previews, errors = [], [], []
    for rel, expected in RASTERS.items():
        path = ROOT / rel
        with rasterio.open(path) as src:
            row = {'archivo': rel, 'bytes': path.stat().st_size,
                   'crs': str(src.crs), 'unidad_crs': src.crs.linear_units,
                   'ancho_px': src.width, 'alto_px': src.height, 'bandas': src.count,
                   'tipos': list(src.dtypes), 'pixel_m': list(src.res),
                   'transformacion_afin': list(src.transform)[:6],
                   'limites': list(src.bounds), 'nodata': src.nodata,
                   'descripciones_banda': list(src.descriptions),
                   'interpretacion_color': [v.name for v in src.colorinterp],
                   'metadatos_generales': src.tags()}
        row['sha256_metadatos_y_tamano'] = fingerprint(row)
        rasters.append(row)
        if row['crs'] != 'EPSG:32719' or any(abs(v-expected) > 1e-9 for v in row['pixel_m']):
            errors.append(f'Grilla distinta de la auditada: {rel}')
    for path in sorted((ROOT/'insumos/pleiades/preview').glob('*/INDEX.HTM')):
        parser = IndexText()
        parser.feed(path.read_text(errors='replace'))
        sampling = parser.field('Image sampling')
        match = re.fullmatch(r'(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)', sampling)
        row = {'archivo': str(path.relative_to(ROOT)), 'sha256_archivo': sha(path),
               'producto': path.parent.name, 'map_name': parser.field('Map Name'),
               'muestreo_literal': sampling,
               'pixel_declarado_m': list(map(float, match.groups())) if match else None,
               'bandas': int(parser.field('Number of spectral bands')),
               'columnas': int(parser.field('Number of columns')),
               'filas': int(parser.field('Number of rows')),
               'nivel_geometrico': parser.field('Geometric Processing Level'),
               'nivel_radiometrico': parser.field('Radiometric Processing Level'),
               'crs_declarado': parser.field('Projected Coordinate System name'),
               'productor': parser.field('Dataset Producer Identification'),
               'fecha_produccion': parser.field('Production Date')}
        previews.append(row)
        if row['pixel_declarado_m'] != [2., 2.] or row['bandas'] != 4 or row['crs_declarado'] != '32719':
            errors.append(f'Índice distinto del auditado: {row["archivo"]}')
    if len(previews) != 6:
        errors.append('Cambió el conjunto de seis índices del proveedor')
    tile_path = ROOT/'insumos/pleiades/tiles/metadata.json'
    tiles = json.loads(tile_path.read_text())
    if tiles['source_transform'] != rasters[1]['transformacion_afin']:
        errors.append('El manifiesto de tiles y el recorte no comparten transformación')
    code = {rel: sha(ROOT/rel) for rel in [
        'python/clip_pleiades.py', 'python/tile_pleiades.py',
        'book-montain/herramientas/auditar_resolucion.py']}
    claims = {
        'celda_mosaico_m': {'valor': [.5, .5], 'estado': 'comprobado_en_cabecera'},
        'muestreo_MS_indices_m': {'valor': [2., 2.], 'estado': 'declarado_en_seis_indices_proveedor',
                                 'alcance': 'No acredita por sí solo que estas escenas originaran C16_17.tif'},
        'pansharpening_mosaico': {'valor': None, 'estado': 'no_verificado'},
        'resolucion_efectiva_mosaico_m': {'valor': None, 'estado': 'no_determinada'},
        'procedencia_escenas_a_mosaico': {'valor': None, 'estado': 'no_documentada'},
    }
    return {'edicion': '2026-12-01', 'version_auditoria': 2,
            'alcance': 'Cabeceras, tamaños, índices y código; sin verificar todo el contenido de píxeles ni resolución óptica.',
            'rasters': rasters, 'indices_proveedor': previews,
            'tiles': {'archivo': str(tile_path.relative_to(ROOT)), 'sha256_archivo': sha(tile_path),
                      'transformacion_afin': tiles['source_transform'], 'lado_px': tiles['tile_size']},
            'codigo_sha256': code, 'afirmaciones': claims, 'errores': errors}


def table(data):
    def fmt(values):
        return ' × '.join(f'{v:g}'.replace('.', ',') for v in values) + ' m'
    src, crop = data['rasters'][:2]
    sampling = data['indices_proveedor'][0]['pixel_declarado_m']
    return '\n'.join([
        '<!-- Ficha generada desde cabeceras e índices del proveedor. -->',
        '| Propiedad | Valor |',
        '|---|---|',
        '| Mosaico utilizado | `insumos/pleiades/C16_17.tif` |',
        f'| Muestreo de productos multiespectrales (MS) | {fmt(sampling)}; cuatro bandas, según los índices del proveedor |',
        f'| Tamaño de celda del mosaico utilizado | {fmt(src["pixel_m"])}; comprobado en la cabecera GeoTIFF |',
        '| Resolución efectiva del mosaico | Sin confirmar; falta el registro de su generación |',
        f'| Bandas del mosaico | {src["bandas"]}, uint16; identificación RGB pendiente |',
        '| Sistema de coordenadas | EPSG:32719 · WGS 84 / UTM 19S |',
        f'| Recorte box-test | {crop["ancho_px"]:,} × {crop["alto_px"]:,} px; conserva la celda del mosaico |'.replace(',', '.'),
        '| NoData | 65535 |',
        '',
    ])


def editorial_errors():
    config = (BOOK/'_quarto.yml').read_text().split('  render:\n')[1].split('  resources:')[0]
    paths = [BOOK/rel for rel in re.findall(r'- (.+\.qmd)', config)]
    paths += list((BOOK/'images/diagramas').glob('*.svg'))
    paths += list((BOOK/'images/diagramas').glob('*.html'))
    paths += [BOOK/'herramientas/mapas_materiales.py']
    banned = ['0,5 m nativos', 'píxel nativo 0,5 m', 'píxel nativo: 0,5 m', '| resolución | 0,5 m/píxel |']
    return [f'Afirmación ambigua en {p.relative_to(BOOK)}: {s}'
            for p in paths for s in banned if s in p.read_text().lower()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compara sin actualizar la evidencia registrada')
    args = parser.parse_args()
    data = collect()
    errors = list(data['errores'])
    if args.check:
        if not REPORT.exists() or json.loads(REPORT.read_text()) != data:
            errors.append('La evidencia actual no coincide con la auditoría registrada: revisar y versionar antes de publicar')
        if not TABLE.exists() or TABLE.read_text() != table(data):
            errors.append('La tabla publicada no coincide con los metadatos auditados')
        errors += editorial_errors()
    if errors:
        print(json.dumps({'estado': 'fallo', 'errores': errors}, ensure_ascii=False, indent=2))
        return 1
    if not args.check:
        REPORT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
        TABLE.write_text(table(data))
    print(json.dumps({'estado': 'verificado', 'rasters': len(data['rasters']),
                      'indices_proveedor': len(data['indices_proveedor']),
                      'pansharpening': 'no verificado', 'resolucion_efectiva': 'no determinada'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
