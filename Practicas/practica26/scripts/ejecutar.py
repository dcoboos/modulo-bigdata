"""Ejecuta cada notebook con kernel independiente y conserva las salidas incluso ante error."""
import json
import time
import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
estado = []
(ROOT / 'datos').mkdir(exist_ok=True)
rutas = sorted((ROOT / 'notebooks/nebulaplay').glob('*.ipynb'))
if os.environ.get('NEBULA_DESDE'):
    rutas = [r for r in rutas if r.name[:2] >= os.environ['NEBULA_DESDE']]
    previo = ROOT / 'datos/ejecucion.json'
    if previo.exists():
        estado = [e for e in json.loads(previo.read_text(encoding='utf-8'))
                  if e['notebook'][:2] < os.environ['NEBULA_DESDE']]
if not os.environ.get('NEBULA_DESDE') and len(rutas) != 6:
    raise RuntimeError(f'Se esperaban seis notebooks; encontrados: {len(rutas)}')
for ruta in rutas:
    print(f'Ejecutando {ruta.name}', flush=True)
    nb = nbformat.read(ruta, as_version=4)
    nbformat.validate(nb)
    registro = {'notebook': ruta.name, 'estado': 'en curso'}
    estado.append(registro)
    inicio = time.monotonic()
    try:
        client = NotebookClient(nb, timeout=3600, kernel_name='python3',
                       resources={'metadata': {'path': str(ROOT)}})
        # Usar el intérprete del entorno de la práctica, sin modificar kernels globales.
        from jupyter_client import KernelManager
        from jupyter_client.kernelspec import KernelSpec
        km = KernelManager(kernel_name='python3')
        km._kernel_spec = KernelSpec(argv=[sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'],
                                     display_name='NébulaPlay Python', language='python')
        client.km = km
        client.owns_km = True
        client.execute()
        registro['estado'] = 'correcto'
    except Exception as exc:
        registro.update(estado='error', error=str(exc))
        raise
    finally:
        registro['segundos'] = round(time.monotonic() - inicio, 2)
        nbformat.write(nb, ruta)
        (ROOT / 'datos/ejecucion.json').write_text(
            json.dumps(estado, ensure_ascii=False, indent=2), encoding='utf-8')
