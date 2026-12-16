"""Plantilla E01 v1.2. Únicamente aporta el límite del dominio, sin predicciones."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from pyogrio.raw import read, write
import rasterio
from rasterio.features import rasterize, shapes
import shapely
from shapely.geometry import shape

BOOK = Path(__file__).resolve().parents[1]
ROOT = BOOK.parent
SCHEMA = {
    'dominio': ('MultiPolygon','dominio_id fuente area_m2 revision_fondo'),
    'ejes': ('LineString','tramo_id clase visibilidad ancho_delimitable'),
    'superficies': ('Polygon','tramo_id'),
    'exclusiones': ('Polygon','motivo'),
    'evidencias': (None,'tramo_id fuente referencia fecha_fuente compatibilidad decision'),
}


def create(path):
    if path.exists():
        raise FileExistsError(path)
    info = json.loads((ROOT/'outputs/jaccard_compuesto_v1/protocolo.json').read_text())
    name = next(k for k in info['sha256_entradas'] if k.endswith('desarrollo_v1/dominio.tif'))
    if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != info['sha256_entradas'][name]:
        raise ValueError('El dominio cambió')
    with rasterio.open(ROOT/name) as src:
        valid = src.read_masks(1)>0
        transform = src.transform
        crs = src.crs.to_string()
    polygons = [shape(g) for g,_ in shapes(valid.astype('uint8'),mask=valid,transform=transform)]
    domain = shapely.MultiPolygon(polygons)
    if not domain.is_valid or domain.area != info['area_m2']:
        raise ValueError('Revisar polígono global')
    for layer,(kind,fields) in SCHEMA.items():
        names = fields.split() + ['autor','fecha','version','notas']
        values = [np.empty(0,dtype=object) for _ in names]
        geom = np.empty(0,dtype=object) if kind else None
        if layer=='dominio':
            geom = np.array([domain.wkb],dtype=object)
            values = [np.array([s]) for s in ('desarrollo',name,domain.area,'pendiente',
                      'plantilla_global.py','2026-12-16','1.2','Límite de celdas válidas. Sin anotación experta.')]
        write(path,geom,values,names,layer=layer,driver='GPKG',geometry_type=kind,
              crs=crs if kind else None)
    meta,_,geom,_ = read(path,layer='dominio')
    restored = rasterize([(shapely.from_wkb(geom[0]),1)],out_shape=valid.shape,transform=transform)
    if meta['crs']!=crs or not np.array_equal(restored,valid):
        raise ValueError('La plantilla no cubre el dominio exacto')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('salida',type=Path)
    create(parser.parse_args().salida)
