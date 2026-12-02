"""Actualiza procedencia sólo de recursos editoriales elaborados en esta revisión."""
from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];p=b/'datos/inventario-recursos.json';d=json.loads(p.read_text());rows={r['copia']:r for r in d['recursos']}
for f in [*b.glob('images/diagramas/*.svg'),*b.glob('images/diagramas/*.html'),*b.glob('images/ejemplos/*.png'),*b.glob('images/materiales/mapas/*'),b/'datos/ejemplos-visuales.json',b/'datos/mapas-materiales.json',b/'datos/auditoria-resolucion.json',b/'datos/figuras-cierre.json',*b.glob('fuentes/*.py.txt')]:
 rel=str(f.relative_to(b))
 if rel not in rows:rows[rel]={'origen':'Elaboración documental; ver herramientas/, datos/ejemplos-visuales.json y datos/mapas-materiales.json','copia':rel,'tipo':'diagrama explicativo o ejemplo; no nueva inferencia'}
 rows[rel]['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
d.update({'corte':'2026-12-01','recursos':list(rows.values())});p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
