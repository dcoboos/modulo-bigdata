"""Genera un proyecto Power BI editable con ocho tablas y tres páginas PBIR."""
import json
import shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'powerbi'
BASE = ROOT / 'datos/nebulaplay/powerbi'
REPORT = OUT / 'Dashboard_NebulaPlay.Report'
MODEL = OUT / 'Dashboard_NebulaPlay.SemanticModel'
SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def literal(value):
    if isinstance(value, bool): value = 'true' if value else 'false'
    elif isinstance(value, (int, float)): value = f'{value}D'
    else: value = "'" + str(value).replace("'", "''") + "'"
    return {'expr': {'Literal': {'Value': value}}}

def color(value):
    return {'solid': {'color': literal(value)}}

def col(table, name):
    return {'Column': {'Expression': {'SourceRef': {'Entity': table}}, 'Property': name}}

def field(table, name, agg=None, measure=False):
    expression = col(table, name)
    ref = f'{table}.{name}'
    if measure:
        expression = {'Measure': {'Expression': {'SourceRef': {'Entity': table}}, 'Property': name}}
    elif agg is not None:
        expression = {'Aggregation': {'Expression': expression, 'Function': agg}}
        ref = f'agg{agg}({ref})'
    return {'field': expression, 'queryRef': ref, 'nativeQueryRef': name}

def measure(table, name): return field(table, name, measure=True)

measures = {
 'kpi_mensual': [
  ('MRR último mes', 'VAR ultimo = MAX(kpi_mensual[mes]) RETURN CALCULATE(SUM(kpi_mensual[mrr_eur]), kpi_mensual[mes] = ultimo)', '#,0.00 €'),
  ('Clientes activos', 'VAR ultimo = MAX(kpi_mensual[mes]) RETURN CALCULATE(SUM(kpi_mensual[activos_fin]), kpi_mensual[mes] = ultimo)', '#,0'),
  ('MRR vs año anterior %', 'VAR ultimo = MAX(kpi_mensual[mes]) VAR actual = CALCULATE(SUM(kpi_mensual[mrr_eur]),kpi_mensual[mes]=ultimo) VAR anterior=CALCULATE(SUM(kpi_mensual[mrr_eur]),kpi_mensual[mes]=EDATE(ultimo,-12)) RETURN DIVIDE(actual-anterior,anterior)', '0.0%'),
  ('Churn medio %', 'AVERAGE(kpi_mensual[tasa_churn_pct])/100', '0.0%')],
 'kpi_pais_plan': [('ARPU', 'DIVIDE(SUM(kpi_pais_plan[mrr_eur]),SUM(kpi_pais_plan[clientes_pagadores]))', '#,0.00 €')],
 'ranking_contenidos': [
  ('Horas líder', 'CALCULATE(SUM(ranking_contenidos[horas]),ranking_contenidos[ranking_global]=1)', '#,0'),
  ('Horas top 10', 'IF(MIN(ranking_contenidos[ranking_global])<=10,SUM(ranking_contenidos[horas]))', '#,0')],
 'riesgo_churn': [
  ('Clientes en riesgo alto', 'CALCULATE(COUNTROWS(riesgo_churn),riesgo_churn[segmento_riesgo]="Alto")', '#,0'),
  ('MRR en riesgo alto', 'CALCULATE(SUM(riesgo_churn[importe_medio_eur_90d]),riesgo_churn[segmento_riesgo]="Alto")', '#,0.00 €')]
}
tables = []
for path in sorted(BASE.glob('*.csv')):
    if path.stem not in {'kpi_mensual','kpi_pais_plan','engagement','ranking_contenidos','bajas_detalle','cohortes_retencion','soporte','riesgo_churn'}:
        continue
    df = pd.read_csv(path, encoding='utf-8-sig')
    columns, types = [], []
    for name in df.columns:
        date = name in {'mes','cohorte','fecha_corte','fecha_estreno'}
        dtype = 'dateTime' if date else 'int64' if pd.api.types.is_integer_dtype(df[name]) else 'double' if pd.api.types.is_numeric_dtype(df[name]) else 'string'
        column = {'name': name, 'dataType': dtype, 'sourceColumn': name, 'summarizeBy': 'none' if dtype in {'string','dateTime'} else 'sum'}
        if date: column['formatString'] = 'yyyy-MM-dd'
        elif dtype == 'double': column['formatString'] = '#,0.00'
        columns.append(column)
        mtype = 'type date' if date else 'Int64.Type' if dtype == 'int64' else 'type number' if dtype == 'double' else 'type text'
        types.append('{"' + name + '", ' + mtype + '}')
    expression = [
      'let',
      f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
      '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
      '    Typed = Table.TransformColumnTypes(Headers, {' + ', '.join(types) + '}, "en-US")',
      'in', '    Typed']
    table = {'name':path.stem, 'columns':columns, 'partitions':[{'name':path.stem,'mode':'import','source':{'type':'m','expression':expression}}]}
    if path.stem in measures:
        table['measures'] = [{'name':n,'expression':e,'formatString':f} for n,e,f in measures[path.stem]]
    tables.append(table)
assert len(tables) == 8
write(MODEL / 'definition.pbism', {'version':'1.0','settings':{}})
write(MODEL / 'model.bim', {'name':'Dashboard_NebulaPlay','compatibilityLevel':1567,
      'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3',
               'tables':tables,'annotations':[{'name':'PBI_QueryOrder','value':json.dumps([t['name'] for t in tables])}]}})
write(OUT / 'Dashboard_NebulaPlay.pbip', {'version':'1.0','artifacts':[{'report':{'path':REPORT.name}}], 'settings':{'enableAutoRecovery':True}})
write(REPORT / 'definition.pbir', {'version':'4.0','datasetReference':{'byPath':{'path':'../'+MODEL.name}}})
write(REPORT / 'definition/version.json', {'$schema':SCHEMA+'versionMetadata/1.0.0/schema.json','version':'2.0.0'})
template = ROOT / '.runtime/Plantilla.Report'
if (template / 'definition/report.json').exists():
    original = json.loads((template / 'definition/report.json').read_text(encoding='utf-8-sig'))
    write(REPORT / 'definition/report.json', {'$schema':SCHEMA+'report/3.0.0/schema.json',
          'themeCollection':original['themeCollection'],'resourcePackages':original['resourcePackages']})
    shutil.copytree(template / 'StaticResources', REPORT / 'StaticResources', dirs_exist_ok=True)
else:
    write(REPORT / 'definition/report.json', {'$schema':SCHEMA+'report/1.0.0/schema.json','themeCollection':{},'layoutOptimization':'None'})

pages = [('negocio','Negocio'),('contenido','Contenido y soporte'),('riesgo','Riesgo de baja')]
write(REPORT / 'definition/pages/pages.json', {'$schema':SCHEMA+'pagesMetadata/1.0.0/schema.json','pageOrder':[p[0] for p in pages],'activePageName':'negocio'})
for name,title in pages:
    write(REPORT / f'definition/pages/{name}/page.json', {'$schema':SCHEMA+'page/1.0.0/schema.json',
          'name':name,'displayName':title,'displayOption':'FitToPage','height':720,'width':1280,
          'objects':{'background':[{'properties':{'color':color('#F2F5FA'),'transparency':literal(0)}}]}})

counter = 0
def visual(page, kind, title, x,y,w,h, roles, sort=None, filters=None, objects=None):
    global counter
    counter += 1
    name = f'v{counter:03d}'
    query = {'queryState':{role:{'projections':projections} for role,projections in roles.items()}}
    if sort: query['sortDefinition'] = {'sort':[{'field':sort[0]['field'],'direction':sort[1]}],'isDefaultSort':False}
    content = {'$schema':SCHEMA+'visualContainer/2.1.0/schema.json','name':name,
      'position':{'x':x,'y':y,'z':counter,'height':h,'width':w,'tabOrder':counter},
      'visual':{'visualType':kind,'query':query,
      'visualContainerObjects':{
       'title':[{'properties':{'show':literal(True),'text':literal(title),'fontSize':literal(12),'fontColor':color('#172B4D')}}],
       'subTitle':[{'properties':{'show':literal(False)}}],
       'background':[{'properties':{'show':literal(True),'color':color('#FFFFFF'),'transparency':literal(0)}}],
       'border':[{'properties':{'show':literal(True),'color':color('#DCE4F0'),'radius':literal(8)}}]},'drillFilterOtherVisuals':True}}
    if kind == 'card':
        objects = {'labels':[{'properties':{'fontSize':literal(28),'color':color('#172B4D')}}],
                   'categoryLabels':[{'properties':{'show':literal(False)}}]}
    if objects: content['visual']['objects'] = objects
    if filters: content['filterConfig'] = filters
    write(REPORT / f'definition/pages/{page}/visuals/{name}/visual.json',content)

def text(page,title,text,y=8,height=48):
    global counter
    counter += 1
    name=f'v{counter:03d}'
    write(REPORT / f'definition/pages/{page}/visuals/{name}/visual.json', {
     '$schema':SCHEMA+'visualContainer/2.1.0/schema.json','name':name,
     'position':{'x':20,'y':y,'z':counter,'height':height,'width':1240,'tabOrder':counter},
     'visual':{'visualType':'textbox','objects':{'general':[{'properties':{'paragraphs':[
       {'textRuns':[{'value':text,'textStyle':{'fontFamily':'Segoe UI','fontSize':'16pt' if y==8 else '10pt','fontWeight':'bold' if y==8 else 'normal','color':'#172B4D'}}]}]}}]},'drillFilterOtherVisuals':True}})

text('negocio','','NÉBULAPLAY  /  Negocio · enero 2025 – agosto 2026')
for i,n in enumerate(['MRR último mes','Clientes activos','MRR vs año anterior %','Churn medio %']):
    visual('negocio','card',n,20+i*310,65,295,90,{'Values':[measure('kpi_mensual',n)]})
visual('negocio','lineClusteredColumnComboChart','Altas, bajas y churn mensual',20,170,760,245,
 {'Category':[field('kpi_mensual','mes')],'Y':[field('kpi_mensual','altas',0),field('kpi_mensual','bajas',0)],'Y2':[field('kpi_mensual','tasa_churn_pct',1)]},(field('kpi_mensual','mes'),'Ascending'))
visual('negocio','donutChart','¿Por qué se van?',800,170,460,245,{'Category':[field('bajas_detalle','motivo_baja')],'Y':[field('bajas_detalle','bajas',0)]})
visual('negocio','stackedAreaChart','MRR por país (EUR)',20,430,610,235,{'Category':[field('kpi_pais_plan','mes')],'Y':[field('kpi_pais_plan','mrr_eur',0)],'Series':[field('kpi_pais_plan','pais')]},(field('kpi_pais_plan','mes'),'Ascending'))
visual('negocio','lineChart','ARPU por plan (EUR)',645,430,410,235,{'Category':[field('kpi_pais_plan','mes')],'Y':[measure('kpi_pais_plan','ARPU')],'Series':[field('kpi_pais_plan','plan')]},(field('kpi_pais_plan','mes'),'Ascending'))
visual('negocio','slicer','Plan (MRR y ARPU)',1070,430,190,235,{'Values':[field('kpi_pais_plan','plan')]})
text('negocio','','Oct 2025: estreno «El último Faro»  ·  Mar 2026: subida del plan Estándar. Importes convertidos a EUR.',675,36)

text('contenido','','NÉBULAPLAY  /  Contenido y soporte')
visual('contenido','clusteredBarChart','Top 10 contenidos por horas',20,65,700,275,{'Category':[field('ranking_contenidos','titulo')],'Y':[measure('ranking_contenidos','Horas top 10')],'Series':[field('ranking_contenidos','origen')]},(measure('ranking_contenidos','Horas top 10'),'Descending'))
visual('contenido','hundredPercentStackedBarChart','Consumo por tipo y dispositivo',740,65,520,185,{'Category':[field('engagement','tipo')],'Y':[field('engagement','horas',0)],'Series':[field('engagement','dispositivo')]})
visual('contenido','card','Horas del contenido líder',740,265,520,90,{'Values':[measure('ranking_contenidos','Horas líder')]})
fill_rule = {'Input':field('cohortes_retencion','pct_retencion',1)['field'],
 'FillRule':{'linearGradient2':{'min':{'color':{'Literal':{'Value':"'#F5C4C6'"}},'value':{'Literal':{'Value':'0D'}}},
                              'max':{'color':{'Literal':{'Value':"'#8AD3B3'"}},'value':{'Literal':{'Value':'100D'}}}}}}
heat_color = {'solid':{'color':{'expr':{'FillRule':fill_rule}}}}
heatmap = {'values':[{'properties':{'backColor':heat_color},
                     'selector':{'data':[{'dataViewWildcard':{'matchingOption':0}}],
                                 'metadata':field('cohortes_retencion','pct_retencion',1)['queryRef']}}]}
visual('contenido','pivotTable','Retención por cohorte (%)',20,355,700,325,{'Rows':[field('cohortes_retencion','cohorte')],'Columns':[field('cohortes_retencion','meses_desde_alta')],'Values':[field('cohortes_retencion','pct_retencion',1)]},objects=heatmap)
visual('contenido','lineChart','Satisfacción del soporte por categoría',740,355,520,325,{'Category':[field('soporte','mes')],'Y':[field('soporte','satisfaccion_media',1)],'Series':[field('soporte','categoria')]},(field('soporte','mes'),'Ascending'))

text('riesgo','','NÉBULAPLAY  /  Riesgo de baja · corte 31/08/2026')
visual('riesgo','card','Clientes en riesgo alto',20,65,300,90,{'Values':[measure('riesgo_churn','Clientes en riesgo alto')]})
visual('riesgo','card','MRR de referencia en riesgo alto (EUR)',335,65,365,90,{'Values':[measure('riesgo_churn','MRR en riesgo alto')]})
visual('riesgo','barChart','Puntuación media por plan',720,65,540,200,{'Category':[field('riesgo_churn','plan_actual')],'Y':[field('riesgo_churn','prob_baja',1)]})
visual('riesgo','columnChart','Clientes por país y segmento de riesgo',20,170,680,200,{'Category':[field('riesgo_churn','pais')],'Y':[field('riesgo_churn','cliente_id',5)],'Series':[field('riesgo_churn','segmento_riesgo')]})
visual('riesgo','scatterChart','Consumo reciente y puntuación de riesgo',720,280,540,380,{'X':[field('riesgo_churn','horas_30d',1)],'Y':[field('riesgo_churn','prob_baja',1)],'Category':[field('riesgo_churn','cliente_id')],'Series':[field('riesgo_churn','segmento_riesgo')]})
high_filter = {'filters':[{'name':'solo_alto','field':col('riesgo_churn','segmento_riesgo'),'type':'Categorical',
 'filter':{'Version':2,'From':[{'Name':'r','Entity':'riesgo_churn','Type':0}],
 'Where':[{'Condition':{'In':{'Expressions':[{'Column':{'Expression':{'SourceRef':{'Source':'r'}},'Property':'segmento_riesgo'}}], 'Values':[[{'Literal':{'Value':"'Alto'"}}]]}}}]}}]}
visual('riesgo','tableEx','Lista de llamadas · riesgo alto',20,385,680,275,{'Values':[field('riesgo_churn',c) for c in ['cliente_id','pais','plan_actual','dias_desde_ultima_sesion','pagos_fallidos_90d','prob_baja']]},(field('riesgo_churn','prob_baja'),'Descending'),filters=high_filter)
text('riesgo','','Puntuaciones sin calibrar. Alto = 10 % con mayor riesgo; Medio = siguiente 20 %. No son probabilidades reales.',675,36)
print(f'Proyecto generado: {OUT / "Dashboard_NebulaPlay.pbip"} · {counter} visuales en tres páginas.')
