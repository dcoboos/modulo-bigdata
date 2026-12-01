"""Calcula una comparación descriptiva; no atribuye causalidad a un antes/después."""
import json
import os
from pathlib import Path

import pandas as pd

BASE = Path(os.environ.get('NEBULA_BASE', '/opt/datos/nebulaplay'))
kpi = pd.read_csv(BASE / 'powerbi/kpi_mensual.csv')
pp = pd.read_csv(BASE / 'powerbi/kpi_pais_plan.csv')
sc = pd.read_csv(BASE / 'powerbi/riesgo_churn.csv')
metricas = pd.read_json(BASE / 'modelos/metricas.json')
feb = kpi.loc[kpi.anio_mes == '2026-02'].iloc[0]
periodo = kpi.loc[kpi.anio_mes.between('2026-03', '2026-05')].sort_values('anio_mes').copy()
base_churn = feb.bajas / feb.activos_inicio
periodo['bajas_esperadas_tasa_febrero'] = periodo.activos_inicio * base_churn
periodo['exceso_bajas_estimado'] = (periodo.bajas - periodo.bajas_esperadas_tasa_febrero).clip(lower=0)
periodo['perdida_mensual_estimada_eur'] = periodo.exceso_bajas_estimado.cumsum() * feb.arpu_eur
pp['anio_mes'] = pp.mes.str[:7]
standard = pp.loc[(pp.plan == 'Estándar') & pp.anio_mes.between('2026-03', '2026-05')]
# Supuesto: cada EUR cobrado en Estándar corresponde a tarifa 11,99.
# No es MRR neto causal: incluye redondeos y posibles recuperaciones.
recargo = standard.mrr_eur.sum() * 2 / 11.99
perdida = periodo.perdida_mensual_estimada_eur.sum()
saldo = recargo - perdida
alto = sc.loc[sc.segmento_riesgo == 'Alto']
gbt = metricas.loc[metricas.modelo == 'GBT'].iloc[0]
veredicto = 'favorable' if saldo >= 0 else 'desfavorable'
texto = (
    f'Entre marzo y mayo de 2026, el recargo de 2 EUR de Estándar aportó aproximadamente '
    f'{recargo:,.2f} EUR acumulados sobre los cobros observados. Frente a la tasa de baja '
    f'de febrero ({base_churn:.2%}), se estiman {periodo.exceso_bajas_estimado.sum():,.0f} bajas '
    f'adicionales y {perdida:,.2f} EUR de ingresos perdidos durante esos tres meses, '
    f'valorando las bajas acumuladas al ARPU de febrero. El saldo estimado es '
    f'{saldo:,.2f} EUR: la comparación descriptiva resulta {veredicto} a corto plazo. '
    f'No demuestra que el precio causara todas esas bajas ni permite concluir sobre el '
    f'valor de vida del cliente; crecimiento, estacionalidad y cambios de plan también influyen. '
    f'Contactaría por orden de riesgo a los {len(alto):,} clientes del segmento Alto '
    f'(ingreso mensual medio agregado de referencia: {alto.importe_medio_eur_90d.sum():,.2f} EUR), '
    f'con ayuda de pago si hay impagos, resolución técnica si hay incidencias y recomendaciones '
    f'personalizadas si ha caído el consumo. Probaría las acciones con un grupo de control '
    f'aleatorio y mediría retención e ingreso incremental neto del coste del incentivo. '
    f'En el test temporal, el GBT obtiene AUC-PR {gbt.auc_pr:.3f} y captura '
    f'{gbt.recall_top10:.1%} de las bajas contactando al 10 % con mayor riesgo. '
    f'Usaría el orden de riesgo: sus puntuaciones con pesos de clase no son probabilidades calibradas.'
)
periodo.to_csv(BASE / 'modelos/comparacion_precio.csv', index=False, encoding='utf-8-sig')
(Path(__file__).resolve().parents[1] / 'CONCLUSIONES.md').write_text('# Conclusiones para dirección\n\n' + texto + '\n', encoding='utf-8')
print(texto)
