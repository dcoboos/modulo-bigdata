"""Empaqueta los entregables, excluyendo datos masivos y entornos instalados."""
import hashlib
import json
import zipfile
from pathlib import Path

import nbformat
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
checks = []
notebooks = sorted((ROOT / 'notebooks/nebulaplay').glob('*.ipynb'))
assert len(notebooks) == 6
for path in notebooks:
    nb = nbformat.read(path, as_version=4)
    nbformat.validate(nb)
    cells = [c for c in nb.cells if c.cell_type == 'code']
    for cell in cells:
        compile(cell.source, str(path), 'exec')
        assert cell.execution_count is not None
        assert not any(o.output_type == 'error' for o in cell.outputs)
    checks.append({'notebook':path.name, 'celdas_ejecutadas':len(cells)})
assert sum(n['celdas_ejecutadas'] for n in checks) == 56
figures = sorted((ROOT / 'datos/nebulaplay/figuras').glob('*.png'))
assert len(figures) == 8
screenshots = sorted((ROOT / 'powerbi/capturas').glob('*.jpg'))
assert len(screenshots) == 3
for path in figures + screenshots:
    with Image.open(path) as img:
        img.verify()
pbix = ROOT / 'Dashboard_NebulaPlay.pbix'
with zipfile.ZipFile(pbix) as z:
    assert z.testzip() is None and 'DataModel' in z.namelist()
    pages = json.loads(z.read('Report/definition/pages/pages.json').decode('utf-8-sig'))
    assert len(pages['pageOrder']) == 3
    names = [json.loads(z.read(f'Report/definition/pages/{n}/page.json').decode('utf-8-sig'))['displayName'] for n in pages['pageOrder']]
assert (ROOT / 'CONCLUSIONES.md').is_file()
metrics = json.loads((ROOT / 'datos/nebulaplay/modelos/metricas.json').read_text(encoding='utf-8'))
manifest = {'ejecucion':'Windows, Python 3.11, Java 17, Apache Spark 4.0.1 local[3]',
 'notebooks':checks, 'figuras':len(figures), 'capturas':len(screenshots),
 'paginas_pbix':names, 'pbix_sha256':hashlib.sha256(pbix.read_bytes()).hexdigest(),
 'metricas':metrics,
 'nota':'El clúster Docker de tres workers está configurado; los resultados incluidos se ejecutaron en modo local.'}
(ROOT / 'VERIFICACION.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

files = set()
for name in ['notebooks/nebulaplay','scripts','conf','powerbi','referencia',
             'datos/nebulaplay/figuras','datos/nebulaplay/modelos','datos/nebulaplay/powerbi']:
    for path in (ROOT / name).rglob('*'):
        if path.is_file() and not any(p in {'.pbi','__pycache__','.ipynb_checkpoints'} for p in path.relative_to(ROOT).parts):
            files.add(path)
for pattern in ['*.md','*.ps1','requirements*.txt','Dockerfile','compose.yaml','*.pbix','VERIFICACION.json','.gitignore']:
    files.update(ROOT.glob(pattern))
files.add(ROOT / 'datos/ejecucion.json')
output = ROOT / 'Practica26_NebulaPlay.zip'
with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as z:
    for path in sorted(files):
        z.write(path, path.relative_to(ROOT).as_posix())
with zipfile.ZipFile(output) as z:
    assert z.testzip() is None
    assert 'Dashboard_NebulaPlay.pbix' in z.namelist()
print(f'Entrega comprobada: {output.name} · {len(files)} archivos · {output.stat().st_size/1e6:.2f} MB')
