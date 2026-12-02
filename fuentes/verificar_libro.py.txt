"""Verifica recursos locales y procedencia después de renderizar el libro."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET

book = Path(__file__).resolve().parents[1]
root = book / 'docs'

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get('id'):
            self.ids.add(values['id'])
        for key in ('href', 'src'):
            if values.get(key):
                self.links.append(values[key])

pages = {}
for path in root.rglob('*.html'):
    if 'site_libs' in path.parts:
        continue
    parser = Links()
    parser.feed(path.read_text())
    pages[path.resolve()] = parser
errors = []
for path, parser in pages.items():
    for link in parser.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (root / unquote(url.path).lstrip('/') if url.path.startswith('/') else path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target = target / 'index.html'
        if not target.exists():
            errors.append({'pagina': str(path.relative_to(root)), 'enlace': link, 'error': 'archivo ausente'})
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append({'pagina': str(path.relative_to(root)), 'enlace': link, 'error': 'ancla ausente'})
inventory = json.loads((book / 'datos/inventario-recursos.json').read_text())
bad_hashes = [item['copia'] for item in inventory['recursos'] if hashlib.sha256((book / item['copia']).read_bytes()).hexdigest() != item['sha256']]
bad_rendered = [item['copia'] for item in inventory['recursos']
                if Path(item['copia']).parts[0] in {'images', 'datos', 'fuentes', 'plantillas'}
                and (not (root / item['copia']).is_file()
                     or hashlib.sha256((root / item['copia']).read_bytes()).hexdigest() != item['sha256'])]
config = (book / '_quarto.yml').read_text()
render_block = config.split('  render:\n', 1)[1].split('  resources:', 1)[0]
expected = [line.strip()[2:] for line in render_block.splitlines() if line.strip().startswith('- ')]
expected_html = {(root / Path(rel).with_suffix('.html')).resolve() for rel in expected}
missing_pages = [str(p.relative_to(root)) for p in expected_html if p not in pages]
svg_errors = []
for svg in (book / 'images/diagramas').glob('*.svg'):
    try:
        node = ET.fromstring(svg.read_text())
        ns = '{http://www.w3.org/2000/svg}'
        if node.tag != ns + 'svg' or not node.attrib.get('viewBox'):
            svg_errors.append(str(svg.name) + ': estructura SVG')
    except ET.ParseError as err:
        svg_errors.append(str(svg.name) + ': ' + str(err))
audit = subprocess.run([
    str(book.parent / 'python/.venv/bin/python'),
    str(book / 'herramientas/auditar_resolucion.py'), '--check',
], capture_output=True, text=True)
try:
    audit_result = json.loads(audit.stdout)
except json.JSONDecodeError:
    audit_result = {'estado': 'fallo', 'detalle': audit.stderr.strip() or audit.stdout.strip()}
result = {
    'paginas_html': sum('images' not in p.relative_to(root).parts for p in pages),
    'diagramas_html': sum('images' in p.relative_to(root).parts for p in pages),
    'enlaces_locales_rotos': errors,
    'recursos_con_hash_incorrecto': bad_hashes,
    'recursos_renderizados_incorrectos': bad_rendered,
    'paginas_esperadas': len(expected_html),
    'paginas_ausentes': missing_pages,
    'errores_svg': svg_errors,
    'auditoria_resolucion': audit_result,
    'style_css_base_identico': (book / 'style.css').read_bytes() == (book / '_base-original/style.css').read_bytes(),
}
(book / 'validacion.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
for report in [book / 'datos/validacion-libro.json', root / 'datos/validacion-libro.json']:
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors or bad_hashes or bad_rendered or missing_pages or svg_errors or audit.returncode or result['paginas_html'] != len(expected_html) or not result['style_css_base_identico']))
