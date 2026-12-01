"""Valida los documentos PBIR con los esquemas públicos oficiales de Microsoft."""
import json
from pathlib import Path
from urllib.request import urlopen

import jsonschema

root = Path(__file__).resolve().parents[1]
cache = root / '.runtime/schema-cache'
cache.mkdir(parents=True, exist_ok=True)
def load(uri):
    import hashlib
    path = cache / (hashlib.sha256(uri.encode()).hexdigest() + '.json')
    if not path.exists():
        # Algunos $id públicos usan un punto donde el recurso alojado usa guion.
        path.write_bytes(urlopen(uri.replace('schema.embedded.json', 'schema-embedded.json'), timeout=30).read())
    return json.loads(path.read_text(encoding='utf-8-sig'))

total = 0
for path in (root / 'powerbi/Dashboard_NebulaPlay.Report/definition').rglob('*.json'):
    instance = json.loads(path.read_text(encoding='utf-8'))
    schema = load(instance['$schema'])
    resolver = jsonschema.RefResolver(base_uri=instance['$schema'], referrer=schema, handlers={'https': load})
    jsonschema.Draft7Validator(schema, resolver=resolver).validate(instance)
    total += 1
print(f'{total} archivos PBIR conformes a los esquemas de Microsoft.')
