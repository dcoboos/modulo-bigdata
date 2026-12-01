"""Permite ejecutar los mismos notebooks en Docker o en Windows."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for path in (root / 'notebooks/nebulaplay').glob('*.ipynb'):
    nb = json.loads(path.read_text(encoding='utf-8'))
    first = True
    for cell in nb['cells']:
        if cell['cell_type'] != 'code':
            continue
        source = ''.join(cell['source'])
        source = source.replace('Path("/opt/datos/nebulaplay")', 'Path(os.environ.get("NEBULA_BASE", "/opt/datos/nebulaplay"))')
        source = source.replace('BASE = "/opt/datos/nebulaplay"', 'BASE = os.environ.get("NEBULA_BASE", "/opt/datos/nebulaplay")')
        if first and 'import os\n' not in source:
            source = 'import os\n' + source
        first = False
        compile(source, str(path), 'exec')
        cell['source'] = source.splitlines(keepends=True)
    path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding='utf-8')
print('Seis notebooks adaptados y sintaxis Python comprobada.')
