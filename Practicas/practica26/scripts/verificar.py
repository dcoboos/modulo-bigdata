"""Comprueba los artefactos reales después de ejecutar los seis notebooks."""
import json
import os
from pathlib import Path

import nbformat
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ROOT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get('NEBULA_BASE', '/opt/datos/nebulaplay'))
ESPERADAS = {
    'nebula_bronze': {'clientes', 'contenidos', 'pagos', 'tickets', 'tipos_cambio', 'visualizaciones'},
    'nebula_silver': {'clientes', 'contenidos', 'pagos', 'tickets', 'tipos_cambio', 'visualizaciones', 'informe_calidad'},
    'nebula_gold': {'bajas_detalle', 'cohortes_retencion', 'engagement', 'kpi_mensual', 'kpi_pais_plan', 'ranking_contenidos', 'soporte'},
    'nebula_ml': {'dataset_churn', 'dataset_scoring', 'metricas_modelos', 'scoring_churn'},
}
spark = SparkSession.builder.appName('nebulaplay_comprobacion').enableHiveSupport().getOrCreate()
try:
    for db, nombres in ESPERADAS.items():
        reales = {t.name for t in spark.catalog.listTables(db)}
        assert reales == nombres, (db, reales, nombres)
        print(f'{db}: {len(reales)} tablas: {", ".join(sorted(reales))}')
    cli = spark.table('nebula_silver.clientes')
    assert cli.count() == cli.select('cliente_id').distinct().count() == 15000
    kpi = spark.table('nebula_gold.kpi_mensual')
    assert kpi.count() == 20
    assert kpi.filter('activos_fin != activos_inicio + altas - bajas').count() == 0
    for tabla, clave in [('clientes', 'cliente_id'), ('visualizaciones', 'evento_id')]:
        df = spark.table(f'nebula_silver.{tabla}')
        assert df.count() == df.select(clave).distinct().count(), tabla
    ds = spark.table('nebula_ml.dataset_churn')
    assert 'fecha_baja' not in ds.columns
    assert ds.count() == ds.select('cliente_id', 'fecha_corte').distinct().count()
    assert ds.filter(~F.col('label').isin(0, 1) | F.col('label').isNull()).count() == 0
    limites = {r.conjunto: (r.minimo, r.maximo) for r in ds.groupBy('conjunto').agg(
        F.min('fecha_corte').alias('minimo'), F.max('fecha_corte').alias('maximo')).collect()}
    assert limites['train'][1] < limites['test'][0]
    sc = spark.table('nebula_ml.scoring_churn')
    assert sc.count() == spark.table('nebula_ml.dataset_scoring').count()
    assert sc.filter(~F.col('prob_baja').between(0, 1) | F.col('prob_baja').isNull()).count() == 0
    assert sc.count() == sc.select('cliente_id').distinct().count()
    assert sc.filter(~F.col('segmento_riesgo').isin('Alto', 'Medio', 'Bajo')).count() == 0
finally:
    spark.stop()

for nombre in ESPERADAS['nebula_gold'] | {'riesgo_churn'}:
    ruta = BASE / 'powerbi' / f'{nombre}.csv'
    assert ruta.is_file() and ruta.stat().st_size > 0, ruta
# Los nombres de las figuras se toman de los notebooks para respetar el enunciado.
import re
requeridas = []
for ruta in sorted((ROOT / 'notebooks/nebulaplay').glob('*.ipynb')):
    nb = nbformat.read(ruta, as_version=4)
    nbformat.validate(nb)
    for cell in nb.cells:
        if cell.cell_type == 'code':
            assert cell.execution_count is not None, (ruta.name, 'celda sin ejecutar')
            assert not any(o.output_type == 'error' for o in cell.outputs), ruta.name
            requeridas += re.findall(r'plt.savefig\(FIG / "([^"]+)"', cell.source)
assert len(requeridas) == 8
for nombre in requeridas:
    ruta = BASE / 'figuras' / nombre
    assert ruta.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'), ruta
metricas = json.loads((BASE / 'modelos/metricas.json').read_text(encoding='utf-8'))
assert len(metricas) == 2
for m in metricas:
    assert 0 <= m['auc_roc'] <= 1 and 0 <= m['auc_pr'] <= 1
assert (BASE / 'modelos/churn_gbt/metadata').is_dir()
print('Comprobación correcta: notebooks, catálogo, CSV, ocho PNG, modelo y métricas.')
pbix = ROOT / 'Dashboard_NebulaPlay.pbix'
if pbix.exists():
    import zipfile
    with zipfile.ZipFile(pbix) as archive:
        assert archive.testzip() is None
        assert 'DataModel' in archive.namelist()
        pages = json.loads(archive.read('Report/definition/pages/pages.json').decode('utf-8-sig'))
        assert len(pages['pageOrder']) == 3
    from PIL import Image
    for name in ['01_negocio.jpg', '02_contenido_soporte.jpg', '03_riesgo_baja.jpg']:
        with Image.open(ROOT / 'powerbi/capturas' / name) as img:
            img.verify()
    print('PBIX íntegro con datos incrustados, tres páginas y tres capturas válidas.')
else:
    print('Pendiente de comprobación manual: PBIX y capturas de las tres páginas.')
