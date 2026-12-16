"""Crea una plantilla E01 vacía sin consultar escenas, anotaciones ni predicciones."""
import argparse
from pathlib import Path
import sqlite3

import numpy as np
from pyogrio import read_info
from pyogrio.raw import write

LAYERS = {
    'subzonas': ('Polygon', 'zona_id ambito vegetacion pendiente sombra tipos_previstos criterio revision_fondo'),
    'ejes': ('LineString', 'zona_id tramo_id clase visibilidad ancho_delimitable'),
    'superficies': ('Polygon', 'zona_id tramo_id'),
    'exclusiones': ('Polygon', 'zona_id motivo'),
    'evidencias': (None, 'zona_id tramo_id fuente referencia fecha_fuente compatibilidad decision'),
}


def create(path):
    if path.exists():
        raise FileExistsError(path)
    for name, (kind, attributes) in LAYERS.items():
        fields = attributes.split() + ['autor', 'fecha', 'version', 'notas']
        write(path, np.empty(0, dtype=object) if kind else None,
              [np.empty(0, dtype=object) for field in fields], fields,
              layer=name, driver='GPKG', geometry_type=kind,
              crs='EPSG:32719' if kind else None)
    for name, (kind, attributes) in LAYERS.items():
        info = read_info(path, layer=name)
        if info['features'] != 0 or info['geometry_type'] != kind:
            raise ValueError(name)
        if kind and info['crs'] != 'EPSG:32719':
            raise ValueError(name)
        if not set(attributes.split()).issubset(info['fields']):
            raise ValueError(name)
    with sqlite3.connect(f'file:{path.resolve()}?mode=ro', uri=True) as conn:
        if conn.execute('PRAGMA integrity_check').fetchone() != ('ok',):
            raise ValueError('GeoPackage incompleto')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('salida', type=Path)
    create(parser.parse_args().salida)
