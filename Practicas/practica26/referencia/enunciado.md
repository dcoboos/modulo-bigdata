# 🧗🏽‍♂️ Practica 26 - Dengeki Senmetsusen

![Imagen](images/practica-26-dengeki-senmetsusen/image-001.png)

# Lakehouse Medallion + Power BI + Machine Learning con PySpark

---

# Introducción

![Imagen](images/practica-26-dengeki-senmetsusen/image-002.png)

---

## Arquitectura de la práctica

![Imagen](images/practica-26-dengeki-senmetsusen/image-003.png)

## Notebooks

![Imagen](images/practica-26-dengeki-senmetsusen/image-004.png)

---

## Sección 0. Preparar el clúster para la práctica

### Paso 0.1 · Añadir las librerías de gráficos y de métricas a la imagen

La imagen `spark-curso:4.1.4` trae `pandas` y `pyarrow`, pero no `matplotlib`, `seaborn` ni `scikit-learn`. Hay que añadirlos **a la imagen** y no con `pip install` dentro de un notebook. Así los tendrán los cinco contenedores y no se perderán al recrearlos.

Abre el `Dockerfile` de `C:\cursos\spark-cluster` y sustituye el **bloque 4** por este:

```docker
# 4. JupyterLab y librerías de Python habituales (+ gráficos y métricas para la práctica de ML)
RUN python3 -m pip install "jupyterlab>=4,<5" ipykernel "pandas>=2.2,<3" "pyarrow>=15" \
      "matplotlib>=3.8,<4" "seaborn>=0.13,<0.14" "scikit-learn>=1.4,<2" \
 && jupyter --version
```

Reconstruye la imagen y recrea los contenedores (los datos y los notebooks se conservan):

```powershell
cd C:\cursos\spark-cluster
docker compose build
docker compose up -d
```

Comprueba las versiones:

```powershell
docker exec jupyter python3 -c "import matplotlib, seaborn, sklearn, numpy, pandas; print('matplotlib', matplotlib.__version__, '| seaborn', seaborn.__version__, '| sklearn', sklearn.__version__, '| pandas', pandas.__version__)"
```

**Salida esperada** (las versiones pueden ser más altas):

```plain text
matplotlib 3.x.x | seaborn 0.13.x | sklearn 1.x.x | pandas 2.x.x
```

### Paso 0.2 · Carpetas de la práctica

En JupyterLab ([http://localhost:8888/lab?token=spark](http://localhost:8888/lab?token=spark)) crea la carpeta `nebulaplay` dentro de la raíz de notebooks. Todo lo que generen los notebooks irá a `/opt/datos/nebulaplay`, que en Windows es `C:\cursos\spark-cluster\datos\nebulaplay`:

```plain text
C:\cursos\spark-cluster\
├── notebooks\nebulaplay\        ← los 6 notebooks de la práctica
└── datos\
    ├── nebulaplay\
    │   ├── raw\                 ← ficheros de origen (Notebook 01)
    │   ├── powerbi\             ← CSV para Power BI (Notebooks 04 y 06)
    │   ├── figuras\             ← gráficos PNG (Notebooks 05 y 06)
    │   └── modelos\             ← modelo entrenado y métricas (Notebook 06)
    └── warehouse\               ← tablas del catálogo (nebula_bronze.db, nebula_silver.db…)
```

### Paso 0.3 · Reglas de trabajo con el clúster

![Imagen](images/practica-26-dengeki-senmetsusen/image-005.png)

---

## Sección 1. El dataset sintético de NébulaPlay

![Imagen](images/practica-26-dengeki-senmetsusen/image-006.png)

### Paso 1.1 · Notebook `01_generacion_datos.ipynb`

Crea el notebook en `nebulaplay/`, con kernel **Python 3 (ipykernel)**, y ejecuta las celdas en orden. Este notebook **no usa Spark**: genera los datos con `numpy` y `pandas` en el contenedor `jupyter` y los escribe en `/opt/datos`, la carpeta que ven todos los nodos del clúster.

**Celda 1 — Configuración y carpetas**

```python
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path("/opt/datos/nebulaplay")
RAW = BASE / "raw"

if RAW.exists():
    shutil.rmtree(RAW)            # regenerar siempre desde cero
for sub in ["clientes", "contenidos", "pagos", "visualizaciones", "tickets", "tipos_cambio"]:
    (RAW / sub).mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2026)  # semilla fija → todos los alumnos obtienen los mismos datos

N_CLIENTES = 15_000
MESES = pd.period_range("2025-01", "2026-08", freq="M")   # 20 meses de actividad
MES_SUBIDA = pd.Period("2026-03", "M")                      # subida de precio del plan Estándar
MES_ESTRENO = pd.Period("2025-10", "M")                     # estreno de la serie estrella

PLANES = np.array(["Básico con anuncios", "Estándar", "Premium"])
def precio_eur(plan_idx, mes):
    """Precio mensual en EUR según plan y mes (Estándar sube de 9,99 a 11,99 en marzo de 2026)."""
    base = np.array([5.99, 9.99, 15.99])[plan_idx]
    if mes >= MES_SUBIDA:
        base = np.where(plan_idx == 1, 11.99, base)
    return base

def sigmoide(x):
    return 1 / (1 + np.exp(-x))

print("Carpeta raw:", RAW)
```

**Celda 2 — Tipos de cambio mensuales (moneda local por 1 EUR)**

```python
n_m = len(MESES)
t = np.arange(n_m)
tasas = {
    "EUR": np.ones(n_m),
    "MXN": np.round(21.4 - 0.05 * t + rng.normal(0, 0.15, n_m), 4),
    "ARS": np.round(1050 * (1.025 ** t) + rng.normal(0, 8, n_m), 2),     # inflación argentina
    "COP": np.round(4480 - 6 * t + rng.normal(0, 40, n_m), 2),
}
df_tc = pd.DataFrame(
    [(mon, str(MESES[i]), tasas[mon][i]) for mon in tasas for i in range(n_m)],
    columns=["moneda", "anio_mes", "unidades_por_eur"],
)
df_tc.to_csv(RAW / "tipos_cambio" / "tipos_cambio.csv", index=False)
df_tc.pivot(index="anio_mes", columns="moneda", values="unidades_por_eur").tail(3)
```

**Celda 3 — Catálogo de contenidos**

```python
TIPOS = {
    "Serie":              (0.45, ["Drama", "Thriller", "Comedia", "Ciencia ficción", "True crime"], (30, 60)),
    "Película":           (0.35, ["Acción", "Comedia", "Drama", "Terror", "Animación"],          (85, 140)),
    "Documental":         (0.12, ["Naturaleza", "Historia", "Sociedad"],                          (40, 90)),
    "Deporte en directo": (0.08, ["Fútbol", "Baloncesto", "Tenis", "Motor"],                      (95, 120)),
}
PREF = ["El último", "La sombra de", "Código", "Operación", "Los hijos de", "Crónicas de",
        "Más allá de", "La noche de", "El secreto de", "Proyecto", "Rumbo a", "La caída de"]
NOMB = ["Faro", "Nébula", "Medianoche", "Aurora", "Mercurio", "Las Cumbres", "Atlántida",
        "Valparaíso", "Andrómeda", "Tormenta", "Cobalto", "Orión", "Madrid 2049", "Las Islas",
        "Cartagena", "Lisboa", "Sierra Negra", "Neón"]
titulos = [f"{p}{n}" for p in PREF for n in NOMB]
rng.shuffle(titulos)

N_CONT = 400
tipo_cont = rng.choice(list(TIPOS), N_CONT, p=[v[0] for v in TIPOS.values()])
filas, i_tit = [], 0
for i in range(N_CONT):
    tipo = tipo_cont[i]
    genero = rng.choice(TIPOS[tipo][1])
    if tipo == "Deporte en directo":
        titulo = f"{genero} en directo · Evento{i:03d}"
    else:
        titulo = titulos[i_tit % len(titulos)] + ("" if i_tit < len(titulos) else f"{i_tit // len(titulos) + 1}")
        i_tit += 1
    original = rng.random() < (0.35 if tipo == "Serie" else 0.15)
    lo, hi = TIPOS[tipo][2]
    filas.append((f"K{i:04d}", titulo, tipo, genero,
                  "Original NébulaPlay" if original else "Licenciado",
                  int(rng.integers(lo, hi + 1))))
df_cont = pd.DataFrame(filas, columns=["contenido_id", "titulo", "tipo", "genero", "origen", "duracion_min"])

# Fecha de estreno: 35 % ya estaba en el catálogo al empezar 2025; el resto se estrena después
estreno = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 600, N_CONT), unit="D")
estreno = np.where(rng.random(N_CONT) < 0.35, pd.Timestamp("2024-06-01"), estreno)
df_cont["fecha_estreno"] = pd.to_datetime(estreno).strftime("%Y-%m-%d")

# La serie estrella: original, thriller, estreno en octubre de 2025
df_cont.loc[0, ["titulo", "tipo", "genero", "origen", "duracion_min", "fecha_estreno"]] = \
    ["El último Faro", "Serie", "Thriller", "Original NébulaPlay", 52, "2025-10-03"]

# Popularidad base (distribución de Zipf) y bonus para los originales
pop = 1 / (np.arange(1, N_CONT + 1) ** 0.9)
rng.shuffle(pop)
pop = pop * np.where(df_cont["origen"].eq("Original NébulaPlay"), 2.0, 1.0)
pop[0] = pop.max() * 3
df_cont.to_csv(RAW / "contenidos" / "contenidos.csv", index=False)
print(f"✅{len(df_cont)} contenidos")
df_cont.head()
```

**Celda 4 — Clientes**

```python
PAISES = {
    "España":    (0.40, "EUR", ["Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao", "Málaga", "Zaragoza"]),
    "México":    (0.25, "MXN", ["Ciudad de México", "Guadalajara", "Monterrey", "Puebla"]),
    "Colombia":  (0.13, "COP", ["Bogotá", "Medellín", "Cali", "Barranquilla"]),
    "Argentina": (0.12, "ARS", ["Buenos Aires", "Córdoba", "Rosario", "Mendoza"]),
    "Portugal":  (0.10, "EUR", ["Lisboa", "Oporto", "Braga"]),
}
pais = rng.choice(list(PAISES), N_CLIENTES, p=[v[0] for v in PAISES.values()])
ciudad = np.array([rng.choice(PAISES[p][2]) for p in pais])
moneda = np.array([PAISES[p][1] for p in pais])
edad = np.clip(rng.normal(36, 12, N_CLIENTES), 18, 80).astype(int)
canal = rng.choice(["Orgánico", "Redes sociales", "Afiliados", "Partner telco", "Campaña TV"],
                   N_CLIENTES, p=[0.30, 0.25, 0.15, 0.15, 0.15])
p_movil = np.clip(0.55 - (edad - 18) * 0.008, 0.10, 0.55)
u = rng.random(N_CLIENTES)
dispositivo = np.where(u < p_movil, "Móvil",
               np.where(u < p_movil + 0.35, "Smart TV",
               np.where(u < p_movil + 0.50, "PC",
               np.where(u < p_movil + 0.60, "Tablet", "Consola"))))
plan = rng.choice(3, N_CLIENTES, p=[0.35, 0.45, 0.20])
plan_inicial = plan.copy()

# Mes de alta: 35 % antes de 2025; el resto, crecimiento con picos en el estreno y en Navidad
meses_alta = pd.period_range("2023-06", "2026-08", freq="M")
w = np.linspace(1, 2.2, len(meses_alta))
for k, m in enumerate(meses_alta):
    if m == MES_ESTRENO: w[k] *= 2.5
    if m.month == 12:    w[k] *= 1.6
    if m < MESES[0]:     w[k] *= 0.55
mes_alta = rng.choice(len(meses_alta), N_CLIENTES, p=w / w.sum())
alta = pd.DatetimeIndex([meses_alta[k].start_time for k in mes_alta]) + \
       pd.to_timedelta(rng.integers(0, 28, N_CLIENTES), unit="D")

# Variables latentes (NO se publican): propensión a la baja y al impago
riesgo = (0.5 * (plan == 0) - 0.4 * (plan == 2) + 0.35 * (dispositivo == "Móvil")
          - 0.25 * (dispositivo == "Smart TV") + 0.6 * (canal == "Afiliados")
          - 0.5 * (canal == "Partner telco") + 0.3 * (pais == "Argentina")
          + 0.15 * (pais == "Colombia") + 0.015 * (30 - edad) + rng.normal(0, 0.35, N_CLIENTES))
# quien se apunta atraído por el estreno de la serie estrella tiene más riesgo de irse al terminarla
riesgo = riesgo + 0.6 * (np.array([meses_alta[k] for k in mes_alta]) == MES_ESTRENO)
riesgo_pago = 0.03 + 0.06 * np.isin(pais, ["Argentina", "Colombia"]) + 0.04 * (canal == "Afiliados")
lam_base = rng.lognormal(np.log(8), 0.4, N_CLIENTES) * \
           pd.Series(dispositivo).map({"Smart TV": 1.25, "Consola": 1.2, "PC": 1.0,
                                       "Tablet": 0.95, "Móvil": 0.85}).to_numpy()
genero_fav = rng.choice(df_cont["genero"].unique(), N_CLIENTES)
print(f"✅{N_CLIENTES} clientes · altas antes de 2025:{(alta < '2025-01-01').mean():.0%}")
```

La Celda 5 es el corazón del generador: recorre los 20 meses y, para cada cliente activo, decide si se da de baja, le cobra, genera sus visualizaciones y sus tickets. Tarda unos segundos.

**Celda 5 — Simulación mes a mes: pagos, visualizaciones, tickets y bajas**

```python
estacional = {1: 1.20, 2: 1.05, 3: 1.0, 4: 0.98, 5: 0.95, 6: 0.90,
              7: 0.85, 8: 0.85, 9: 0.98, 10: 1.05, 11: 1.10, 12: 1.25}
dur = df_cont["duracion_min"].to_numpy()
tipo_arr = df_cont["tipo"].to_numpy()
gen_arr = df_cont["genero"].to_numpy()
est_arr = pd.to_datetime(df_cont["fecha_estreno"]).to_numpy()
DISPOS = np.array(["Smart TV", "Móvil", "PC", "Tablet", "Consola"])
METODOS = {"EUR": (["Tarjeta", "PayPal", "Factura operador"], [0.6, 0.25, 0.15]),
           "OTRA": (["Tarjeta", "Mercado Pago", "Factura operador"], [0.5, 0.35, 0.15])}

# los clientes que ya estaban antes de 2025 llegan con cierto desgaste acumulado
fatiga = np.where(alta < MESES[0].start_time, rng.exponential(0.35, N_CLIENTES), 0.0)
impago_prev = np.zeros(N_CLIENTES, bool)
ticket_malo_prev = np.zeros(N_CLIENTES, bool)
salto_prev = np.zeros(N_CLIENTES)
# estado de partida de los clientes antiguos (como si la simulación viniera de antes)
antiguo = alta < MESES[0].start_time
salto_prev = np.where(antiguo & (rng.random(N_CLIENTES) < 0.07), rng.uniform(0.7, 1.3, N_CLIENTES), 0.0)
impago_prev = antiguo & (rng.random(N_CLIENTES) < riesgo_pago * 0.4)
baja = np.full(N_CLIENTES, np.datetime64("NaT", "ns"))
motivo = np.full(N_CLIENTES, "", dtype=object)
pagos, vis, tickets = [], [], []
n_sesion = n_pago = n_ticket = 0

for m in MESES:
    ini, fin = m.start_time, m.end_time.normalize()
    vivo = (alta <= fin) & np.isnat(baja)
    idx = np.where(vivo)[0]
    if len(idx) == 0:
        continue
    nuevo = alta[idx] >= ini
    tenure = ((fin - alta[idx]).days / 30.4).to_numpy()

    # 1) Evolución de la fatiga (desenganche) y cambios de plan
    deriva = 0.01 + 0.05 * sigmoide(riesgo[idx])
    # «shock» de desenganche (p. ej. ha terminado su serie favorita): el consumo cae de golpe
    shock = np.where(rng.random(len(idx)) < 0.04 + 0.06 * sigmoide(riesgo[idx]), rng.uniform(1.0, 1.8, len(idx)), 0)
    shock = np.where(nuevo, 0, shock)
    fatiga[idx] = np.clip(fatiga[idx] + np.where(nuevo, 0, rng.normal(deriva, 0.12)) + shock, 0, 3)
    salto = shock
    baja_plan = (rng.random(len(idx)) < 0.008 + 0.02 * fatiga[idx]) & (plan[idx] > 0)
    sube_plan = (rng.random(len(idx)) < (0.02 if m.month == 12 else 0.01)) & (plan[idx] < 2) & ~baja_plan
    plan[idx] = plan[idx] - baja_plan + sube_plan

    # 2) Decisión de baja (con señales del mes anterior → el modelo podrá anticiparla)
    subida = np.where(plan[idx] == 1,
                      np.where((m >= MES_SUBIDA) & (m < MES_SUBIDA + 3), 0.9,
                               np.where(m >= MES_SUBIDA + 3, 0.35, 0)), 0)
    logit = (-6.0 + 0.9 * riesgo[idx] + 0.5 * fatiga[idx] + 3.0 * salto_prev[idx] + 3.0 * impago_prev[idx]
             + 1.6 * ticket_malo_prev[idx] + 1.3 * subida + 0.7 * (tenure < 3) + 1.5 * baja_plan)
    se_va = (rng.random(len(idx)) < sigmoide(logit)) & ~nuevo
    dia_baja = ini + pd.to_timedelta(rng.integers(0, m.days_in_month, len(idx)), unit="D")
    for j in np.where(se_va)[0]:
        c = idx[j]
        baja[c] = dia_baja[j]
        if impago_prev[c]:                      motivo[c] = "Pago fallido"
        elif subida[j] > 0 and rng.random() < 0.6: motivo[c] = "Precio"
        elif ticket_malo_prev[c]:               motivo[c] = "Problemas técnicos"
        elif fatiga[c] > 1.2:                   motivo[c] = "Falta de contenido"
        else: motivo[c] = rng.choice(["Precio", "Otro", "Falta de contenido"], p=[0.4, 0.35, 0.25])

    # el desenganche pesa en la decisión de los dos meses siguientes (se va diluyendo)
    salto_prev[idx] = np.maximum(salto, 0.5 * salto_prev[idx])

    # Ventana activa de cada cliente dentro del mes
    v_ini = np.maximum(alta[idx].to_numpy(), np.datetime64(ini, "ns"))
    v_fin = np.where(np.isnat(baja[idx]), np.datetime64(fin, "ns") + np.timedelta64(23, "h"),
                     baja[idx]).astype("datetime64[ns]")
    frac = np.clip((v_fin - v_ini) / np.timedelta64(1, "D") / m.days_in_month, 0, 1)

    # 3) Pagos (cobro mensual el día de alta; fallos según riesgo de impago y fatiga)
    dia_cobro = np.minimum(alta[idx].day.to_numpy(), 28)
    f_cobro = np.datetime64(ini, "ns") + (dia_cobro - 1).astype("timedelta64[D]")
    cobra = (f_cobro >= v_ini) & (f_cobro <= v_fin)
    p_fallo = riesgo_pago[idx] + 0.03 * fatiga[idx]
    falla = cobra & (rng.random(len(idx)) < p_fallo)
    recupera = falla & (rng.random(len(idx)) < 0.6)
    impago_prev[:] = False
    impago_prev[idx[falla & ~recupera]] = True
    precio = precio_eur(plan[idx], m)
    for j in np.where(cobra)[0]:
        c = idx[j]
        mon = moneda[c]
        tasa = tasas[mon][MESES.get_loc(m)]
        imp = precio[j] * tasa                       # precio en moneda local al cambio del mes
        imp = round(imp, 2) if mon in ("EUR", "MXN") else float(round(imp))
        met_l, met_p = METODOS["EUR" if mon == "EUR" else "OTRA"]
        met = rng.choice(met_l, p=met_p)
        n_pago += 1
        pagos.append((f"P{n_pago:07d}", f"C{c:05d}", f_cobro[j], PLANES[plan[c]], mon, imp,
                      "Fallido" if falla[j] else "OK", met))
        if recupera[j]:
            n_pago += 1
            pagos.append((f"P{n_pago:07d}", f"C{c:05d}", f_cobro[j] + np.timedelta64(3, "D"),
                          PLANES[plan[c]], mon, imp, "OK", met))

    # 4) Visualizaciones
    lam = lam_base[idx] * estacional[m.month] * np.exp(-0.9 * fatiga[idx]) * frac
    if m in (MES_ESTRENO, MES_ESTRENO + 1):
        lam *= 1.3
    n_ses = rng.poisson(lam)
    cli = np.repeat(idx, n_ses)
    if len(cli):
        ini_ses = np.repeat(v_ini, n_ses)
        fin_ses = np.repeat(v_fin, n_ses)
        dur_ns = (fin_ses - ini_ses).astype("int64")
        fecha = ini_ses + (dur_ns * rng.random(len(cli))).astype("int64").astype("timedelta64[ns]")
        # Contenido: elegible si ya se ha estrenado; los estrenos recientes pesan el triple
        elig = est_arr <= np.datetime64(fin, "ns")
        recien = (est_arr > np.datetime64(ini, "ns") - np.timedelta64(60, "D")) & elig
        w_c = pop * elig * np.where(recien, 3.0, 1.0)
        if m == MES_ESTRENO or m == MES_ESTRENO + 1:
            w_c[0] *= 4
        cont = rng.choice(N_CONT, len(cli), p=w_c / w_c.sum())
        usa_fav = rng.random(len(cli)) < 0.5
        for g in np.unique(gen_arr):
            sel = usa_fav & (genero_fav[cli] == g)
            wg = w_c * (gen_arr == g)
            if sel.any() and wg.sum() > 0:
                cont[sel] = rng.choice(N_CONT, sel.sum(), p=wg / wg.sum())
        comp = np.clip(rng.beta(5, 1.6, len(cli)) - 0.15 * fatiga[cli], 0.02, 1.0)
        episodios = np.where(tipo_arr[cont] == "Serie", rng.integers(1, 4, len(cli)), 1)
        minutos = np.round(dur[cont] * comp * episodios, 1)
        disp = np.where(rng.random(len(cli)) < 0.75, dispositivo[cli], rng.choice(DISPOS, len(cli)))
        u = rng.random(len(cli))
        pl = plan[cli]
        calidad = np.where(pl == 0, np.where(u < 0.6, "SD", "HD"),
                  np.where(pl == 1, np.where(u < 0.15, "SD", "HD"),
                                    np.where(u < 0.55, "4K", "HD")))
        calidad = np.where((disp == "Móvil") & (calidad == "4K"), "HD", calidad)
        ids = np.arange(n_sesion + 1, n_sesion + len(cli) + 1)
        n_sesion += len(cli)
        vis.append(pd.DataFrame({
            "evento_id": [f"E{i:08d}" for i in ids],
            "cliente_id": [f"C{c:05d}" for c in cli],
            "ts": pd.to_datetime(fecha).strftime("%Y-%m-%dT%H:%M:%S"),
            "contenido_id": df_cont["contenido_id"].to_numpy()[cont],
            "dispositivo": disp, "calidad": calidad,
            "minutos_vistos": minutos, "completado": comp >= 0.85,
            "anio_mes": str(m),
        }))

    # 5) Tickets de soporte
    n_t = rng.poisson(0.04 + 0.08 * fatiga[idx] + 0.6 * falla)
    ticket_malo_prev[:] = False
    for j in np.where(n_t > 0)[0]:
        c = idx[j]
        for _ in range(n_t[j]):
            cat = "Facturación" if (falla[j] and rng.random() < 0.7) else \
                  rng.choice(["Técnico", "Contenido", "Cuenta", "Facturación"], p=[0.4, 0.3, 0.15, 0.15])
            sat = int(np.clip(np.round(rng.normal(4.1 - 0.6 * fatiga[c] - (0.8 if cat == "Facturación" else 0), 1)), 1, 5))
            horas = round(float(rng.lognormal(np.log(10 if cat == "Técnico" else 5), 0.8)), 1)
            f_t = pd.Timestamp(v_ini[j]) + (pd.Timestamp(v_fin[j]) - pd.Timestamp(v_ini[j])) * rng.random()
            n_ticket += 1
            tickets.append((f"T{n_ticket:06d}", f"C{c:05d}", f_t.strftime("%Y-%m-%d %H:%M:%S"),
                            cat, sat if rng.random() > 0.12 else None, horas))
            if sat <= 2:
                ticket_malo_prev[c] = True
    print(f"{m}: activos={len(idx):5d}  bajas={se_va.sum():4d}  sesiones={len(cli):7d}")
```

**Salida esperada** (últimas líneas):

```plain text
2026-02: activos= 8680  bajas= 345  sesiones=  46489
2026-03: activos= 8854  bajas= 503  sesiones=  44285
2026-04: activos= 8884  bajas= 523  sesiones=  43608
...
2026-08: activos= 9365  bajas= 419  sesiones=  38287
```

Fíjate en el salto de bajas en **marzo de 2026**: es la subida de precio.

**Celda 6 — Ensamblar las tablas**

```python
df_cli = pd.DataFrame({
    "cliente_id": [f"C{c:05d}" for c in range(N_CLIENTES)],
    "fecha_alta": alta.strftime("%Y-%m-%d"),
    "pais": pais, "ciudad": ciudad, "edad": edad,
    "canal_adquisicion": canal, "dispositivo_principal": dispositivo,
    "plan_inicial": PLANES[plan_inicial],
    "fecha_baja": pd.to_datetime(baja).strftime("%Y-%m-%d"),
    "motivo_baja": np.where(motivo == "", None, motivo),
})
df_cli["fecha_baja"] = df_cli["fecha_baja"].where(df_cli["fecha_baja"] != "NaT")   # NaT → vacío en el CSV
df_pag = pd.DataFrame(pagos, columns=["pago_id", "cliente_id", "fecha_pago", "plan", "moneda",
                                      "importe", "estado", "metodo_pago"])
df_pag["fecha_pago"] = pd.to_datetime(df_pag["fecha_pago"]).dt.strftime("%Y-%m-%d")
df_vis = pd.concat(vis, ignore_index=True)
df_tic = pd.DataFrame(tickets, columns=["ticket_id", "cliente_id", "fecha_apertura", "categoria",
                                        "satisfaccion", "horas_resolucion"])
df_tic["satisfaccion"] = df_tic["satisfaccion"].astype("Int64")
print(f"clientes={len(df_cli):,}  pagos={len(df_pag):,}  visualizaciones={len(df_vis):,}  tickets={len(df_tic):,}")
print(f"Clientes que se dieron de baja:{df_cli['fecha_baja'].notna().mean():.1%}")
```

**Celda 7 — Ensuciar los datos (errores típicos de sistemas reales)**

```python
def muestra(n, frac):
    return rng.random(n) < frac

# Clientes: países mal escritos, edades imposibles, dispositivos en mayúsculas y duplicados
m_ = muestra(len(df_cli), 0.05)
df_cli.loc[m_, "pais"] = df_cli.loc[m_, "pais"].map(
    {"España": "españa ", "México": "Mexico", "Colombia": "COLOMBIA", "Argentina": "argentina", "Portugal": "PT"})
df_cli.loc[muestra(len(df_cli), 0.01), "edad"] = rng.choice([0, 7, 130, 999])
m_ = muestra(len(df_cli), 0.03)
df_cli.loc[m_, "dispositivo_principal"] = df_cli.loc[m_, "dispositivo_principal"].str.upper()
df_cli = pd.concat([df_cli, df_cli.sample(frac=0.005, random_state=1)], ignore_index=True)

# Pagos: fechas dd/mm/yyyy, importes con coma decimal, estados en minúsculas e importes vacíos
df_pag["importe"] = df_pag["importe"].astype(str)
m_ = muestra(len(df_pag), 0.05)
df_pag.loc[m_, "fecha_pago"] = pd.to_datetime(df_pag.loc[m_, "fecha_pago"]).dt.strftime("%d/%m/%Y")
m_ = muestra(len(df_pag), 0.04)
df_pag.loc[m_, "importe"] = df_pag.loc[m_, "importe"].str.replace(".", ",", regex=False)
m_ = muestra(len(df_pag), 0.03)
df_pag.loc[m_, "estado"] = df_pag.loc[m_, "estado"].str.lower()
df_pag.loc[muestra(len(df_pag), 0.005), "importe"] = ""

# Visualizaciones: eventos duplicados, minutos negativos o imposibles, clientes y contenidos huérfanos
df_vis = pd.concat([df_vis, df_vis.sample(frac=0.01, random_state=2)], ignore_index=True)
df_vis.loc[muestra(len(df_vis), 0.003), "minutos_vistos"] = -5.0
df_vis.loc[muestra(len(df_vis), 0.002), "minutos_vistos"] = 2880.0
df_vis.loc[muestra(len(df_vis), 0.002), "cliente_id"] = None
df_vis.loc[muestra(len(df_vis), 0.002), "contenido_id"] = "K9999"

# Tickets: tickets sin cliente
df_tic.loc[muestra(len(df_tic), 0.005), "cliente_id"] = None
print("✅ Datos ensuciados")
```

**Celda 8 — Guardar la zona raw (CSV y JSON Lines, como llegarían de cada sistema)**

```python
df_cli.to_csv(RAW / "clientes" / "clientes_crm.csv", index=False)
anio_pago = np.where(df_pag["fecha_pago"].str.contains("/"),
                     df_pag["fecha_pago"].str[-4:], df_pag["fecha_pago"].str[:4])
for anio, g in df_pag.groupby(anio_pago):
    g.to_csv(RAW / "pagos" / f"pagos_{anio}.csv", index=False)
for mes, g in df_vis.groupby("anio_mes"):
    g.drop(columns="anio_mes").to_json(RAW / "visualizaciones" / f"eventos_{mes}.jsonl",
                                       orient="records", lines=True, force_ascii=False)
df_tic.to_csv(RAW / "tickets" / "tickets_soporte.csv", index=False)

for p in sorted(RAW.rglob("*.*")):
    print(f"{p.relative_to(BASE)}{p.stat().st_size / 1e6:6.1f} MB")
```

Abre `C:\cursos\spark-cluster\datos\nebulaplay\raw` en el Explorador de archivos: verás las seis carpetas de origen. Abre `pagos_2025.csv` con el Bloc de notas y busca una fecha con `/` o un importe entre comillas con coma: son los errores que tendrá que corregir la capa Silver.

---

## Sección 2. Pipeline 1 · Capa Bronze — ingesta tal cual

**Principio de Bronze:** guardar los datos **exactamente como llegan**, todo como texto, y añadir solo metadatos de linaje (de qué fichero vienen, de qué sistema y cuándo se ingirieron). Si mañana descubres un error en Silver, puedes reprocesar desde Bronze sin volver a pedir los datos a los sistemas de origen.

### Paso 2.1 · Notebook `02_bronze.ipynb`

**Celda 1 — Sesión Spark con catálogo persistente (Hive metastore)**

```python
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("nebulaplay_02_bronze")
    .config("spark.sql.shuffle.partitions", "12")   # pocos datos → pocas particiones
    .enableHiveSupport()
    .getOrCreate()
)

BASE = "/opt/datos/nebulaplay"
RAW = f"{BASE}/raw"
spark.sql("CREATE DATABASE IF NOT EXISTS nebula_bronze")
print("Spark", spark.version, "·", spark.sparkContext.master)
```

**Salida esperada:**

```plain text
Spark 4.1.4 · spark://spark-master:7077
```

**Celda 2 — Funciones de ingesta: todo como texto + metadatos de auditoría**

```python
def auditar(df, fuente):
    """Añade las columnas de linaje que tendrá toda tabla Bronze."""
    return (df
            .withColumn("_fichero_origen", F.col("_metadata.file_name"))
            .withColumn("_fuente", F.lit(fuente))
            .withColumn("_ingesta_ts", F.current_timestamp()))

def guardar_bronze(df, tabla):
    df.write.mode("overwrite").format("parquet").saveAsTable(f"nebula_bronze.{tabla}")
    n = spark.table(f"nebula_bronze.{tabla}").count()
    print(f"✅ nebula_bronze.{tabla:<16}{n:>9,} filas")

def ingestar_csv(carpeta, tabla, fuente):
    df = (spark.read
          .option("header", True)
          .option("inferSchema", False)      # en Bronze NO se interpretan tipos
          .csv(f"{RAW}/{carpeta}"))
    guardar_bronze(auditar(df, fuente), tabla)
```

> `_metadata.file_name` es una columna oculta que Spark añade a toda lectura de ficheros. Es la forma moderna de saber de qué fichero viene cada fila (sustituye a `input_file_name()`).

**Celda 3 — Ingesta de las fuentes CSV**

```python
ingestar_csv("clientes",     "clientes",     "crm")
ingestar_csv("contenidos",   "contenidos",   "catalogo")
ingestar_csv("pagos",        "pagos",        "pasarela_pagos")
ingestar_csv("tickets",      "tickets",      "zendesk")
ingestar_csv("tipos_cambio", "tipos_cambio", "banco_central")
```

**Celda 4 — Ingesta de los eventos de la app (JSON Lines) con esquema explícito**

```python
esquema_eventos = """
    evento_id STRING, cliente_id STRING, ts STRING, contenido_id STRING,
    dispositivo STRING, calidad STRING, minutos_vistos STRING, completado STRING
"""
df_eventos = spark.read.schema(esquema_eventos).json(f"{RAW}/visualizaciones")
guardar_bronze(auditar(df_eventos, "app_eventos"), "visualizaciones")
```

**Salida esperada:**

```plain text
✅ nebula_bronze.clientes            15,075 filas
✅ nebula_bronze.contenidos             400 filas
✅ nebula_bronze.pagos              147,700 filas
✅ nebula_bronze.tickets             20,896 filas
✅ nebula_bronze.tipos_cambio            80 filas
✅ nebula_bronze.visualizaciones    788,444 filas
```

> En los eventos JSON se fija un **esquema explícito con todo ****`STRING`**. Si se dejara inferir, Spark convertiría `minutos_vistos` en número y los valores imposibles pasarían desapercibidos. En Bronze no se interpreta nada.

**Celda 5 — Inventario de la capa Bronze**

```python
spark.sql("SHOW TABLES IN nebula_bronze").show()
(spark.table("nebula_bronze.visualizaciones")
      .groupBy("_fichero_origen").count().orderBy("_fichero_origen").show(25, truncate=False))
```

**Celda 6 — Primer vistazo a la suciedad de los datos**

```python
print("Países tal y como llegan del CRM:")
spark.table("nebula_bronze.clientes").groupBy("pais").count().orderBy(F.desc("count")).show()

print("Importes con coma decimal, vacíos o fechas dd/MM/yyyy:")
(spark.table("nebula_bronze.pagos")
      .select(
          F.sum(F.col("importe").contains(",").cast("int")).alias("importes_con_coma"),
          F.sum((F.col("importe").isNull()).cast("int")).alias("importes_vacios"),
          F.sum(F.col("fecha_pago").contains("/").cast("int")).alias("fechas_dd_mm_yyyy"),
      ).show())
```

**Celda 7 — Liberar el clúster y el catálogo**

```python
spark.stop()
```

---

## Sección 3. Pipeline 1 · Capa Silver — limpieza y estandarización

![Imagen](images/practica-26-dengeki-senmetsusen/image-007.png)

### Paso 3.1 · Notebook `03_silver.ipynb`

**Celda 1 — Sesión y lectura de Bronze**

```python
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("nebulaplay_03_silver")
    .config("spark.sql.shuffle.partitions", "12")
    .enableHiveSupport()
    .getOrCreate()
)
spark.sql("CREATE DATABASE IF NOT EXISTS nebula_silver")

b_cli = spark.table("nebula_bronze.clientes")
b_con = spark.table("nebula_bronze.contenidos")
b_pag = spark.table("nebula_bronze.pagos")
b_vis = spark.table("nebula_bronze.visualizaciones")
b_tic = spark.table("nebula_bronze.tickets")
b_tc  = spark.table("nebula_bronze.tipos_cambio")
AUDIT = ["_fichero_origen", "_fuente", "_ingesta_ts"]

def mapa(diccionario):
    """Convierte un dict de Python en un mapa de Spark para normalizar valores."""
    return F.create_map(*[F.lit(x) for kv in diccionario.items() for x in kv])
```

**Celda 2 — Silver CLIENTES: normalizar países y dispositivos, validar edades, deduplicar**

```python
PAISES = {"españa": "España", "espana": "España", "es": "España",
          "méxico": "México", "mexico": "México", "mx": "México",
          "colombia": "Colombia", "co": "Colombia",
          "argentina": "Argentina", "ar": "Argentina",
          "portugal": "Portugal", "pt": "Portugal"}
DISPOSITIVOS = {"smart tv": "Smart TV", "móvil": "Móvil", "movil": "Móvil",
                "pc": "PC", "tablet": "Tablet", "consola": "Consola"}
MONEDA = {"España": "EUR", "Portugal": "EUR", "México": "MXN", "Colombia": "COP", "Argentina": "ARS"}

edad = F.col("edad").try_cast("int")
s_cli = (b_cli
    .drop(*AUDIT)
    .dropDuplicates()                                   # filas idénticas
    .dropDuplicates(["cliente_id"])                     # un registro por cliente
    .withColumn("pais", mapa(PAISES)[F.lower(F.trim("pais"))])
    .withColumn("dispositivo_principal", mapa(DISPOSITIVOS)[F.lower(F.trim("dispositivo_principal"))])
    .withColumn("edad", F.when(edad.between(18, 100), edad))       # edad imposible → nulo
    .withColumn("fecha_alta", F.to_date("fecha_alta"))
    .withColumn("fecha_baja", F.to_date("fecha_baja"))
    .withColumn("moneda", mapa(MONEDA)[F.col("pais")])
)
print("Clientes:", s_cli.count(), "· países:", [r.pais for r in s_cli.select("pais").distinct().collect()])
s_cli.show(5)
```

**Salida esperada** (primera línea):

```plain text
Clientes: 15000 · países: ['España', 'Argentina', 'Colombia', 'Portugal', 'México']
```

**Celda 3 — Silver CONTENIDOS y TIPOS DE CAMBIO**

```python
s_con = (b_con.drop(*AUDIT)
    .withColumn("duracion_min", F.col("duracion_min").try_cast("int"))
    .withColumn("fecha_estreno", F.to_date("fecha_estreno")))

s_tc = (b_tc.drop(*AUDIT)
    .withColumn("unidades_por_eur", F.col("unidades_por_eur").try_cast("double")))
s_tc.groupBy("moneda").agg(F.min("unidades_por_eur").alias("min"),
                           F.max("unidades_por_eur").alias("max")).show()
```

**Celda 4 — Silver PAGOS: fechas en dos formatos, coma decimal y conversión a EUR**

```python
fecha_pago = F.coalesce(
    F.try_to_timestamp("fecha_pago", F.lit("yyyy-MM-dd")),
    F.try_to_timestamp("fecha_pago", F.lit("dd/MM/yyyy")),
).cast("date")
importe = F.regexp_replace(F.trim("importe"), ",", ".").try_cast("double")

s_pag = (b_pag.drop(*AUDIT)
    .withColumn("fecha_pago", fecha_pago)
    .withColumn("importe_local", importe)
    .withColumn("estado", F.when(F.upper(F.trim("estado")) == "OK", "OK").otherwise("Fallido"))
    .filter(F.col("fecha_pago").isNotNull() & F.col("importe_local").isNotNull())
    .withColumn("anio_mes", F.date_format("fecha_pago", "yyyy-MM"))
    .join(s_tc, ["moneda", "anio_mes"], "left")
    .withColumn("importe_eur", F.round(F.col("importe_local") / F.col("unidades_por_eur"), 2))
    .join(s_cli.select("cliente_id"), "cliente_id", "left_semi")        # solo clientes conocidos
    .select("pago_id", "cliente_id", "fecha_pago", "anio_mes", "plan", "moneda",
            "importe_local", "importe_eur", "estado", "metodo_pago")
)
s_pag.groupBy("moneda").agg(F.round(F.avg("importe_local"), 2).alias("media_local"),
                            F.round(F.avg("importe_eur"), 2).alias("media_eur")).show()
```

**Salida esperada:** aunque los importes locales son muy distintos (unos 10 € equivalen a unos 200 MXN, 14.000 ARS o 44.000 COP), en EUR todos rondan los **10 €**. Esa es la prueba de que la conversión es correcta.

```plain text
+------+-----------+---------+
|moneda|media_local|media_eur|
+------+-----------+---------+
|   EUR|      10.14|    10.14|
|   MXN|     211.87|    10.17|
|   COP|   44306.61|     9.99|
|   ARS|   13865.31|     9.99|
+------+-----------+---------+
```

**Celda 5 — Silver VISUALIZACIONES: duplicados, minutos imposibles y huérfanos**

```python
minutos = F.col("minutos_vistos").try_cast("double")
s_vis = (b_vis.drop(*AUDIT)
    .dropDuplicates(["evento_id"])
    .withColumn("ts", F.to_timestamp("ts"))
    .withColumn("minutos_vistos", minutos)
    .filter(minutos.between(0.5, 600))                                  # fuera negativos y 2.880 min
    .filter(F.col("cliente_id").isNotNull())
    .join(s_cli.select("cliente_id"), "cliente_id", "left_semi")
    .join(s_con.select("contenido_id"), "contenido_id", "left_semi")
    .withColumn("completado", F.col("completado") == "true")
    .withColumn("fecha", F.to_date("ts"))
    .withColumn("anio_mes", F.date_format("ts", "yyyy-MM"))
    .withColumn("hora", F.hour("ts"))
    .withColumn("dia_semana", F.date_format("ts", "E"))
)
```

**Celda 6 — Silver TICKETS**

```python
s_tic = (b_tic.drop(*AUDIT)
    .filter(F.col("cliente_id").isNotNull())
    .join(s_cli.select("cliente_id"), "cliente_id", "left_semi")
    .withColumn("fecha_apertura", F.to_timestamp("fecha_apertura"))
    .withColumn("satisfaccion", F.col("satisfaccion").try_cast("int"))
    .withColumn("horas_resolucion", F.col("horas_resolucion").try_cast("double"))
    .withColumn("anio_mes", F.date_format("fecha_apertura", "yyyy-MM")))
```

**Celda 7 — Guardar la capa Silver**

```python
def guardar_silver(df, tabla, particion=None):
    w = df.write.mode("overwrite").format("parquet")
    if particion:
        w = w.partitionBy(particion)
    w.saveAsTable(f"nebula_silver.{tabla}")

guardar_silver(s_cli, "clientes")
guardar_silver(s_con, "contenidos")
guardar_silver(s_tc,  "tipos_cambio")
guardar_silver(s_pag, "pagos")
guardar_silver(s_vis, "visualizaciones", particion="anio_mes")
guardar_silver(s_tic, "tickets")
spark.sql("SHOW TABLES IN nebula_silver").show()
```

> `visualizaciones` se guarda **particionada por ****`anio_mes`**: en `datos\warehouse\nebula_silver.db\visualizaciones` verás una carpeta por mes. Las consultas que filtran por mes solo leen las carpetas necesarias (*partition pruning*).

**Celda 8 — Informe de calidad: cuánto se ha limpiado en cada tabla**

```python
filas = []
for tabla in ["clientes", "contenidos", "pagos", "visualizaciones", "tickets"]:
    n_b = spark.table(f"nebula_bronze.{tabla}").count()
    n_s = spark.table(f"nebula_silver.{tabla}").count()
    filas.append((tabla, n_b, n_s, n_b - n_s, round(100 * (n_b - n_s) / n_b, 2)))
informe = spark.createDataFrame(filas, "tabla STRING, filas_bronze LONG, filas_silver LONG, "
                                       "descartadas LONG, pct_descartado DOUBLE")
informe.write.mode("overwrite").saveAsTable("nebula_silver.informe_calidad")
informe.show()

print("Clientes con edad no válida (se conservan con edad nula):",
      spark.table("nebula_silver.clientes").filter(F.col("edad").isNull()).count())
```

**Salida esperada:**

```plain text
+---------------+------------+------------+-----------+--------------+
|          tabla|filas_bronze|filas_silver|descartadas|pct_descartado|
+---------------+------------+------------+-----------+--------------+
|       clientes|       15075|       15000|         75|           0.5|
|     contenidos|         400|         400|          0|           0.0|
|          pagos|      147700|      146962|        738|           0.5|
|visualizaciones|      788444|      773648|      14796|          1.88|
|        tickets|       20896|       20777|        119|          0.57|
+---------------+------------+------------+-----------+--------------+

Clientes con edad no válida (se conservan con edad nula): 125
```

**Celda 9 — Liberar el clúster**

```python
spark.stop()
```

---

## Sección 4. Pipeline 1 · Capa Gold — KPIs de negocio

![Imagen](images/practica-26-dengeki-senmetsusen/image-008.png)

![Imagen](images/practica-26-dengeki-senmetsusen/image-009.png)

### Paso 4.1 · Notebook `04_gold.ipynb`

**Celda 1 — Sesión, tablas Silver y calendario de meses**

```python
from pathlib import Path

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("nebulaplay_04_gold")
    .config("spark.sql.shuffle.partitions", "12")
    .enableHiveSupport()
    .getOrCreate()
)
spark.sql("CREATE DATABASE IF NOT EXISTS nebula_gold")
BASE = "/opt/datos/nebulaplay"

cli = spark.table("nebula_silver.clientes")
con = spark.table("nebula_silver.contenidos")
pag = spark.table("nebula_silver.pagos")
vis = spark.table("nebula_silver.visualizaciones")
tic = spark.table("nebula_silver.tickets")

# Calendario: un registro por mes con su primer y último día
meses = (spark.sql("SELECT explode(sequence(DATE'2025-01-01', DATE'2026-08-01', INTERVAL 1 MONTH)) AS mes")
         .withColumn("fin_mes", F.last_day("mes"))
         .withColumn("anio_mes", F.date_format("mes", "yyyy-MM")))

# Plan actual de cada cliente = plan de su último pago
w_ult = Window.partitionBy("cliente_id").orderBy(F.desc("fecha_pago"))
plan_actual = (pag.withColumn("rn", F.row_number().over(w_ult))
                  .filter("rn = 1").select("cliente_id", F.col("plan").alias("plan_actual")))
cli = cli.join(plan_actual, "cliente_id", "left") \
         .withColumn("plan_actual", F.coalesce("plan_actual", "plan_inicial"))

def guardar_gold(df, tabla):
    df.write.mode("overwrite").format("parquet").saveAsTable(f"nebula_gold.{tabla}")
    print(f"✅ nebula_gold.{tabla:<26}{spark.table(f'nebula_gold.{tabla}').count():>6,} filas")
```

**Celda 2 — Gold 1: KPIs mensuales del negocio (clientes, churn, MRR, ARPU, horas)**

```python
estado_mes = (meses.crossJoin(cli.select("cliente_id", "fecha_alta", "fecha_baja"))
    .select("mes", "anio_mes",
        ((F.col("fecha_alta") < F.col("mes")) &
         (F.col("fecha_baja").isNull() | (F.col("fecha_baja") >= F.col("mes")))).cast("int").alias("activo_inicio"),
        ((F.col("fecha_alta") <= F.col("fin_mes")) &
         (F.col("fecha_baja").isNull() | (F.col("fecha_baja") > F.col("fin_mes")))).cast("int").alias("activo_fin"),
        F.col("fecha_alta").between(F.col("mes"), F.col("fin_mes")).cast("int").alias("alta"),
        F.coalesce(F.col("fecha_baja").between(F.col("mes"), F.col("fin_mes")), F.lit(False)).cast("int").alias("baja"))
    .groupBy("mes", "anio_mes")
    .agg(F.sum("activo_inicio").alias("activos_inicio"), F.sum("activo_fin").alias("activos_fin"),
         F.sum("alta").alias("altas"), F.sum("baja").alias("bajas")))

ingresos_mes = (pag.groupBy("anio_mes").agg(
    F.round(F.sum(F.when(F.col("estado") == "OK", F.col("importe_eur"))), 2).alias("mrr_eur"),
    F.countDistinct(F.when(F.col("estado") == "OK", F.col("cliente_id"))).alias("clientes_pagadores"),
    F.round(100 * F.avg((F.col("estado") == "Fallido").cast("int")), 2).alias("pct_pagos_fallidos")))

uso_mes = vis.groupBy("anio_mes").agg(
    F.round(F.sum("minutos_vistos") / 60, 0).alias("horas_vistas"),
    F.count("*").alias("sesiones"))

kpi_mensual = (estado_mes.join(ingresos_mes, "anio_mes", "left").join(uso_mes, "anio_mes", "left")
    .withColumn("tasa_churn_pct", F.round(100 * F.col("bajas") / F.col("activos_inicio"), 2))
    .withColumn("arpu_eur", F.round(F.col("mrr_eur") / F.col("clientes_pagadores"), 2))
    .withColumn("horas_por_cliente", F.round(F.col("horas_vistas") / F.col("activos_fin"), 1))
    .withColumn("evento", F.when(F.col("anio_mes") == "2025-10", "Estreno «El último Faro»")
                           .when(F.col("anio_mes") == "2026-03", "Subida de precio Estándar"))
    .orderBy("mes"))
guardar_gold(kpi_mensual, "kpi_mensual")
spark.table("nebula_gold.kpi_mensual").select(
    "anio_mes", "activos_fin", "altas", "bajas", "tasa_churn_pct", "mrr_eur", "arpu_eur", "evento").show(20, truncate=False)
```

**Salida esperada** (fragmento):

```plain text
+--------+-----------+-----+-----+--------------+--------+--------+-------------------------+
|anio_mes|activos_fin|altas|bajas|tasa_churn_pct|mrr_eur |arpu_eur|evento                   |
+--------+-----------+-----+-----+--------------+--------+--------+-------------------------+
|2025-09 |6297       |494  |263  |4.34          |61299.75|9.85    |NULL                     |
|2025-10 |7283       |1262 |276  |4.38          |70857.36|9.85    |Estreno «El último Faro» |
...
|2026-02 |8335       |568  |345  |4.25          |80454.33|9.85    |NULL                     |
|2026-03 |8351       |519  |503  |6.03          |88952.61|10.67   |Subida de precio Estándar|
|2026-04 |8361       |533  |523  |6.26          |88582.5 |10.61   |NULL                     |
...
```

Lee la tabla como lo haría dirección:

- **Octubre de 2025:** el estreno multiplica por 2,5 las altas (de 494 a 1.262).
- **Marzo de 2026:** el MRR sube casi un 11 % por la subida de precio, pero el churn pasa del 4,3 % al 6,0 % y en abril llega al 6,3 %. **¿Compensa?** Es la pregunta que tendrá que responder el dashboard.
**Celda 3 — Gold 2: ingresos por país y plan**

```python
kpi_pais_plan = (pag.join(cli.select("cliente_id", "pais"), "cliente_id")
    .withColumn("mes", F.to_date(F.concat("anio_mes", F.lit("-01"))))
    .groupBy("mes", "pais", "plan")
    .agg(F.round(F.sum(F.when(F.col("estado") == "OK", F.col("importe_eur"))), 2).alias("mrr_eur"),
         F.countDistinct(F.when(F.col("estado") == "OK", F.col("cliente_id"))).alias("clientes_pagadores"),
         F.sum((F.col("estado") == "Fallido").cast("int")).alias("pagos_fallidos"))
    .withColumn("arpu_eur", F.round(F.col("mrr_eur") / F.col("clientes_pagadores"), 2)))
guardar_gold(kpi_pais_plan, "kpi_pais_plan")
```

**Celda 4 — Gold 3: engagement por género, tipo de contenido y dispositivo**

```python
engagement = (vis.join(con.select("contenido_id", "tipo", "genero", "origen"), "contenido_id")
    .withColumn("mes", F.to_date(F.concat("anio_mes", F.lit("-01"))))
    .groupBy("mes", "tipo", "genero", "origen", "dispositivo", "calidad")
    .agg(F.count("*").alias("sesiones"),
         F.round(F.sum("minutos_vistos") / 60, 1).alias("horas"),
         F.countDistinct("cliente_id").alias("espectadores"),
         F.round(100 * F.avg(F.col("completado").cast("int")), 1).alias("pct_completado")))
guardar_gold(engagement, "engagement")
```

**Celda 5 — Gold 4: ranking de contenidos**

```python
ranking = (vis.groupBy("contenido_id")
    .agg(F.round(F.sum("minutos_vistos") / 60, 0).alias("horas"),
         F.countDistinct("cliente_id").alias("espectadores_unicos"),
         F.round(100 * F.avg(F.col("completado").cast("int")), 1).alias("pct_completado"))
    .join(con, "contenido_id")
    .withColumn("ranking_global", F.dense_rank().over(Window.orderBy(F.desc("horas"))))
    .withColumn("ranking_en_tipo", F.dense_rank().over(Window.partitionBy("tipo").orderBy(F.desc("horas"))))
    .select("ranking_global", "ranking_en_tipo", "titulo", "tipo", "genero", "origen",
            "fecha_estreno", "horas", "espectadores_unicos", "pct_completado"))
guardar_gold(ranking, "ranking_contenidos")
spark.table("nebula_gold.ranking_contenidos").orderBy("ranking_global").show(10, truncate=False)
```

**Celda 6 — Gold 5: bajas por motivo, país y plan**

```python
bajas = (cli.filter(F.col("fecha_baja").isNotNull())
    .withColumn("mes", F.trunc("fecha_baja", "month"))
    .groupBy("mes", "pais", "plan_actual", "motivo_baja", "canal_adquisicion")
    .agg(F.count("*").alias("bajas")))
guardar_gold(bajas, "bajas_detalle")
```

**Celda 7 — Gold 6: cohortes de retención (mes de alta × meses de antigüedad)**

```python
cohorte = (cli.filter(F.col("fecha_alta") >= "2025-01-01")
    .withColumn("cohorte", F.trunc("fecha_alta", "month")))
tam_cohorte = cohorte.groupBy("cohorte").agg(F.count("*").alias("clientes_cohorte"))
retencion = (cohorte.crossJoin(meses.select("mes", "fin_mes"))
    .filter(F.col("mes") >= F.col("cohorte"))
    .withColumn("sigue_activo", (F.col("fecha_baja").isNull() | (F.col("fecha_baja") > F.col("fin_mes"))).cast("int"))
    .groupBy("cohorte", "mes").agg(F.sum("sigue_activo").alias("clientes_activos"))
    .join(tam_cohorte, "cohorte")
    .withColumn("meses_desde_alta", F.months_between("mes", "cohorte").cast("int"))
    .withColumn("pct_retencion", F.round(100 * F.col("clientes_activos") / F.col("clientes_cohorte"), 1)))
guardar_gold(retencion, "cohortes_retencion")
```

**Celda 8 — Gold 7: soporte (volumen, satisfacción y tiempos)**

```python
soporte = (tic.withColumn("mes", F.trunc("fecha_apertura", "month"))
    .groupBy("mes", "categoria")
    .agg(F.count("*").alias("tickets"),
         F.round(F.avg("satisfaccion"), 2).alias("satisfaccion_media"),
         F.round(F.avg("horas_resolucion"), 1).alias("horas_resolucion_media"),
         F.round(100 * F.avg(F.col("satisfaccion").isNotNull().cast("int")), 1).alias("pct_valorados")))
guardar_gold(soporte, "soporte")
```

**Celda 9 — Exportar las tablas Gold a CSV para Power BI**

```python
SALIDA = Path(BASE) / "powerbi"
SALIDA.mkdir(parents=True, exist_ok=True)
for tabla in ["kpi_mensual", "kpi_pais_plan", "engagement", "ranking_contenidos",
              "bajas_detalle", "cohortes_retencion", "soporte"]:
    pdf = spark.table(f"nebula_gold.{tabla}").toPandas()          # las tablas Gold son pequeñas
    pdf.to_csv(SALIDA / f"{tabla}.csv", index=False, encoding="utf-8-sig")
    print(f"📄 powerbi/{tabla}.csv  ({len(pdf):,} filas)")
```

> **¿Por qué ****`toPandas()`**** aquí?** Las tablas Gold son pequeñas (como mucho unos miles de filas), así que pasarlas al driver es seguro y genera **un único CSV con nombre limpio**, que es lo que espera Power BI. Con tablas grandes nunca se hace esto: se escribe con Spark y se conecta la herramienta de BI al motor.

**Celda 10 — Liberar el clúster**

```python
spark.stop()
```

---

## Sección 5. Pipeline 1 · Dashboard en Power BI Desktop

Los CSV están en `C:\cursos\spark-cluster\datos\nebulaplay\powerbi`. Power BI Desktop se ejecuta en Windows y los lee directamente, porque es una carpeta compartida con los contenedores.

### Paso 5.1 · Configuración regional (¡antes de importar!)

Los CSV usan **punto decimal** (`10.61`) y fechas ISO (`2026-03-01`). Con la configuración regional en español, Power BI interpretaría `10.61` como 1.061.

1. **Archivo → Opciones y configuración → Opciones**
2. En **ARCHIVO ACTUAL → Configuración regional**, elige **Inglés (Estados Unidos)** en *Configuración regional para la importación*
3. **Aceptar**
### Paso 5.2 · Importar las 7 tablas

Para cada CSV: **Inicio → Obtener datos → Texto/CSV** → selecciona el fichero → comprueba *Origen de archivo* **65001: Unicode (UTF-8)** y *Delimitador* **Coma** → **Cargar**.

Importa `kpi_mensual`, `kpi_pais_plan`, `engagement`, `ranking_contenidos`, `bajas_detalle`, `cohortes_retencion` y `soporte`. En la vista **Datos** comprueba que las columnas `mes` y `cohorte` son de tipo **Fecha** y las de importes, **Número decimal**.

> Las tablas son independientes, así que no hace falta crear relaciones: cada visual usa una sola tabla. En los visuales con `mes` en el eje, abre el desplegable del campo y elige **mes** en vez de *Jerarquía de fechas*.

### Paso 5.3 · Medidas DAX

Selecciona la tabla `kpi_mensual` → **Herramientas de tabla → Nueva medida**, y crea estas medidas (copia y pega cada una):

```plain text
MRR último mes =
VAR ultimo = MAX ( kpi_mensual[mes] )
RETURN CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = ultimo )
```

```plain text
Clientes activos =
VAR ultimo = MAX ( kpi_mensual[mes] )
RETURN CALCULATE ( SUM ( kpi_mensual[activos_fin] ), kpi_mensual[mes] = ultimo )
```

```plain text
MRR vs año anterior % =
VAR ultimo = MAX ( kpi_mensual[mes] )
VAR actual = CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = ultimo )
VAR anterior = CALCULATE ( SUM ( kpi_mensual[mrr_eur] ), kpi_mensual[mes] = EDATE ( ultimo, -12 ) )
RETURN DIVIDE ( actual - anterior, anterior )
```

```plain text
Churn medio % = AVERAGE ( kpi_mensual[tasa_churn_pct] ) / 100
```

En la tabla `kpi_pais_plan`:

```plain text
ARPU = DIVIDE ( SUM ( kpi_pais_plan[mrr_eur] ), SUM ( kpi_pais_plan[clientes_pagadores] ) )
```

Da formato a `MRR vs año anterior %` y a `Churn medio %` como **Porcentaje**, y a `MRR último mes` y a `ARPU` como **Moneda (€)**.

### Paso 5.4 · Página 1 «Negocio»

| Visual | Configuración |
| --- | --- |
| 4 **tarjetas** | `MRR último mes`, `Clientes activos`, `MRR vs año anterior %`, `Churn medio %` |
| **Gráfico de columnas agrupadas y líneas** | Tabla `kpi_mensual` · Eje X: `mes` · Columnas: `altas` y `bajas` · Línea: `tasa_churn_pct`. Título: *Altas, bajas y churn mensual* |
| **Gráfico de áreas apiladas** | Tabla `kpi_pais_plan` · Eje X: `mes` · Eje Y: `mrr_eur` · Leyenda: `pais`. Título: *MRR por país (EUR)* |
| **Gráfico de líneas** | Tabla `kpi_pais_plan` · Eje X: `mes` · Eje Y: medida `ARPU` · Leyenda: `plan` |
| **Gráfico de anillos** | Tabla `bajas_detalle` · Leyenda: `motivo_baja` · Valores: `bajas`. Título: *¿Por qué se van?* |
| **Segmentación** | Tabla `kpi_pais_plan` · Campo: `plan` |

> **Anota los eventos:** en el gráfico de columnas y líneas, activa **Etiquetas de datos** solo para la línea, o añade un cuadro de texto que señale octubre de 2025 (estreno) y marzo de 2026 (subida de precio). Un dashboard que cuenta *qué pasó* vale más que uno que solo enseña números.

### Paso 5.5 · Página 2 «Contenido y soporte»

| Visual | Configuración |
| --- | --- |
| **Gráfico de barras agrupadas** | Tabla `ranking_contenidos` · Eje Y: `titulo` · Eje X: `horas` · Leyenda: `origen`. En el panel **Filtros**: `titulo` → *Filtrado N superior* → **10** por `horas`. Título: *Top 10 contenidos* |
| **Gráfico de barras apiladas 100 %** | Tabla `engagement` · Eje Y: `tipo` · Eje X: `horas` · Leyenda: `dispositivo` |
| **Matriz de cohortes** | Tabla `cohortes_retencion` · Filas: `cohorte` (elige `cohorte`, no la jerarquía) · Columnas: `meses_desde_alta` · Valores: `pct_retencion` (resumen **Promedio**). En **Formato → Elementos de celda → Color de fondo**: activado (escala de colores de rojo a verde) |
| **Gráfico de líneas** | Tabla `soporte` · Eje X: `mes` · Eje Y: `satisfaccion_media` (Promedio) · Leyenda: `categoria` |
| **Tarjeta** | Tabla `ranking_contenidos` · `horas` del título con `ranking_global` = 1 (filtro del visual: `ranking_global` es 1) |

La **matriz de cohortes** es el visual más revelador: a los 6 meses sigue activo el **71 %** de los clientes que entraron con el estreno de «El último Faro», frente al 77–85 % de las cohortes vecinas. Muchos venían solo por la serie y se fueron al terminarla.

### Paso 5.6 · Guardar

**Archivo → Guardar** como `Dashboard_NebulaPlay.pbix` y haz una captura de cada página: son la **evidencia de entrega del Pipeline 1**. La página 3 se añade al final del Pipeline 2.

> Si vuelves a ejecutar el Pipeline 1 (por ejemplo, tras corregir algo en Silver), basta con pulsar **Inicio → Actualizar** en Power BI.

---

## Sección 6. Pipeline 2 · Ingeniería de características para predecir bajas

![Imagen](images/practica-26-dengeki-senmetsusen/image-010.png)

### Fotos mensuales y validación fuera de tiempo

![Imagen](images/practica-26-dengeki-senmetsusen/image-011.png)

### Paso 6.1 · Notebook `05_features_churn.ipynb`

**Celda 1 — Sesión, librerías de gráficos y tablas Silver**

```python
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("nebulaplay_05_features")
    .config("spark.sql.shuffle.partitions", "12")
    .enableHiveSupport()
    .getOrCreate()
)
spark.sql("CREATE DATABASE IF NOT EXISTS nebula_ml")
BASE = "/opt/datos/nebulaplay"
FIG = Path(BASE) / "figuras"
FIG.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid", palette="deep")

cli = spark.table("nebula_silver.clientes")
pag = spark.table("nebula_silver.pagos")
vis = spark.table("nebula_silver.visualizaciones")
tic = spark.table("nebula_silver.tickets")
con = spark.table("nebula_silver.contenidos")
```

**Celda 2 — Función de ingeniería de características a una fecha de corte**

```python
ORDEN_PLAN = F.create_map(F.lit("Básico con anuncios"), F.lit(0), F.lit("Estándar"), F.lit(1),
                          F.lit("Premium"), F.lit(2))

def construir_features(fecha_corte: str, con_etiqueta: bool, horizonte_dias: int = 30):
    """Una fila por cliente activo en fecha_corte. Solo usa datos anteriores o iguales a la fecha de corte.
    Si con_etiqueta=True, añade label = 1 si el cliente se da de baja en los horizonte_dias siguientes."""
    corte = F.to_date(F.lit(fecha_corte))
    dias_hasta = lambda c: F.datediff(corte, c)

    # 1) Población: clientes con al menos 30 días de antigüedad y activos en la fecha de corte
    base = (cli.filter((F.col("fecha_alta") <= F.date_sub(corte, 30)) &
                       (F.col("fecha_baja").isNull() | (F.col("fecha_baja") > corte)))
               .select("cliente_id", "pais", "edad", "canal_adquisicion", "dispositivo_principal",
                       dias_hasta("fecha_alta").alias("antiguedad_dias"), "fecha_baja"))

    # 2) Pagos: plan actual, plan de hace 90 días, impagos e importe medio
    p = pag.filter(F.col("fecha_pago") <= corte)
    w = Window.partitionBy("cliente_id").orderBy(F.desc("fecha_pago"))
    plan_hoy = (p.withColumn("rn", F.row_number().over(w)).filter("rn = 1")
                 .select("cliente_id", F.col("plan").alias("plan_actual")))
    plan_antes = (p.filter(F.col("fecha_pago") <= F.date_sub(corte, 90))
                   .withColumn("rn", F.row_number().over(w)).filter("rn = 1")
                   .select("cliente_id", F.col("plan").alias("plan_hace_90d")))
    f_pag = (p.groupBy("cliente_id").agg(
        F.sum(((F.col("estado") == "Fallido") & (dias_hasta("fecha_pago") <= 90)).cast("int")).alias("pagos_fallidos_90d"),
        F.sum(((F.col("estado") == "Fallido") & (dias_hasta("fecha_pago") <= 180)).cast("int")).alias("pagos_fallidos_180d"),
        F.avg(F.when((F.col("estado") == "OK") & (dias_hasta("fecha_pago") <= 90), F.col("importe_eur"))).alias("importe_medio_eur_90d")))

    # 3) Consumo: volumen, tendencia, recencia y variedad
    v = (vis.filter(F.col("fecha") <= corte)
            .join(con.select("contenido_id", "genero", "origen"), "contenido_id")
            .withColumn("d", dias_hasta("fecha")))
    f_vis = v.groupBy("cliente_id").agg(
        F.sum(F.when(F.col("d") < 30, F.col("minutos_vistos"))).alias("min_30d"),
        F.sum(F.when(F.col("d").between(30, 89), F.col("minutos_vistos"))).alias("min_30_90d"),
        F.sum((F.col("d") < 30).cast("int")).alias("sesiones_30d"),
        F.sum((F.col("d") < 90).cast("int")).alias("sesiones_90d"),
        F.min("d").alias("dias_desde_ultima_sesion"),
        F.avg(F.when(F.col("d") < 90, F.col("completado").cast("int"))).alias("pct_completado_90d"),
        F.countDistinct(F.when(F.col("d") < 90, F.col("genero"))).alias("generos_distintos_90d"),
        F.avg(F.when(F.col("d") < 90, (F.col("dispositivo") == "Móvil").cast("int"))).alias("pct_movil_90d"),
        F.avg(F.when(F.col("d") < 90, (F.col("origen") == "Original NébulaPlay").cast("int"))).alias("pct_originales_90d"))

    # 4) Soporte
    t = tic.filter(F.to_date("fecha_apertura") <= corte).withColumn("d", dias_hasta(F.to_date("fecha_apertura")))
    f_tic = t.groupBy("cliente_id").agg(
        F.sum((F.col("d") < 90).cast("int")).alias("tickets_90d"),
        F.sum(((F.col("d") < 90) & (F.col("categoria") == "Facturación")).cast("int")).alias("tickets_facturacion_90d"),
        F.avg(F.when(F.col("d") < 90, F.col("satisfaccion"))).alias("satisfaccion_media_90d"),
        F.min("d").alias("dias_desde_ultimo_ticket"))

    df = (base.join(plan_hoy, "cliente_id", "left").join(plan_antes, "cliente_id", "left")
              .join(f_pag, "cliente_id", "left").join(f_vis, "cliente_id", "left")
              .join(f_tic, "cliente_id", "left"))

    # 5) Variables derivadas
    df = (df
        .fillna({"pagos_fallidos_90d": 0, "pagos_fallidos_180d": 0, "min_30d": 0, "min_30_90d": 0,
                 "sesiones_30d": 0, "sesiones_90d": 0, "generos_distintos_90d": 0,
                 "tickets_90d": 0, "tickets_facturacion_90d": 0})
        .withColumn("horas_30d", F.round(F.col("min_30d") / 60, 2))
        .withColumn("horas_30_90d", F.round(F.col("min_30_90d") / 60, 2))
        # tendencia: horas del último mes frente a la media mensual de los dos anteriores
        .withColumn("tendencia_consumo", F.round((F.col("horas_30d") + 1) / (F.col("horas_30_90d") / 2 + 1), 3))
        .withColumn("dias_desde_ultima_sesion", F.coalesce("dias_desde_ultima_sesion", "antiguedad_dias"))
        .withColumn("dias_desde_ultimo_ticket", F.coalesce("dias_desde_ultimo_ticket", F.lit(365)))
        .withColumn("valoro_soporte", F.col("satisfaccion_media_90d").isNotNull().cast("int"))
        .withColumn("plan_bajado_90d", (ORDEN_PLAN[F.col("plan_actual")] < ORDEN_PLAN[F.col("plan_hace_90d")]).cast("int"))
        .withColumn("plan_subido_90d", (ORDEN_PLAN[F.col("plan_actual")] > ORDEN_PLAN[F.col("plan_hace_90d")]).cast("int"))
        .fillna({"plan_bajado_90d": 0, "plan_subido_90d": 0})
        # la subida de precio de marzo de 2026 solo «escuece» en los tres meses siguientes
        .withColumn("subida_precio_reciente",
                    ((F.col("plan_actual") == "Estándar") &
                     corte.between(F.lit("2026-03-01").cast("date"), F.lit("2026-05-31").cast("date"))).cast("int"))
        .withColumn("fecha_corte", corte)
        .drop("min_30d", "min_30_90d", "plan_hace_90d"))

    if con_etiqueta:
        df = df.withColumn("label", (F.col("fecha_baja").isNotNull() &
                                     (F.col("fecha_baja") <= F.date_add(corte, horizonte_dias))).cast("int"))
    return df.drop("fecha_baja")      # la fecha de baja NUNCA puede ser una variable (fuga de datos)
```

**Celda 3 — Fotos mensuales: 4 para entrenar, 1 posterior para test y 1 para el scoring final**

```python
CORTES_TRAIN = ["2026-03-31", "2026-04-30", "2026-05-31", "2026-06-30"]
CORTE_TEST = "2026-07-31"        # validación «fuera de tiempo»: un mes que el modelo nunca ha visto
CORTE_SCORING = "2026-08-31"     # hoy: ¿quién se va en septiembre?

fotos = [construir_features(c, con_etiqueta=True).withColumn("conjunto", F.lit("train")) for c in CORTES_TRAIN]
fotos.append(construir_features(CORTE_TEST, con_etiqueta=True).withColumn("conjunto", F.lit("test")))
ds = fotos[0]
for f in fotos[1:]:
    ds = ds.unionByName(f)
ds.write.mode("overwrite").saveAsTable("nebula_ml.dataset_churn")

construir_features(CORTE_SCORING, con_etiqueta=False) \
    .write.mode("overwrite").saveAsTable("nebula_ml.dataset_scoring")

ds = spark.table("nebula_ml.dataset_churn")
(ds.groupBy("conjunto", "fecha_corte")
   .agg(F.count("*").alias("clientes"), F.round(100 * F.avg("label"), 2).alias("pct_bajas_30d"))
   .orderBy("fecha_corte").show())
print(f"Scoring (corte{CORTE_SCORING}):{spark.table('nebula_ml.dataset_scoring').count():,} clientes")
```

**Salida esperada:**

```plain text
+--------+-----------+--------+-------------+
|conjunto|fecha_corte|clientes|pct_bajas_30d|
+--------+-----------+--------+-------------+
|   train| 2026-03-31|    7848|         6.54|
|   train| 2026-04-30|    7828|         5.84|
|   train| 2026-05-31|    7901|         4.89|
|   train| 2026-06-30|    8025|         4.87|
|    test| 2026-07-31|    8197|         4.88|
+--------+-----------+--------+-------------+
```

### Paso 6.2 · Análisis exploratorio con gráficos

**Celda 4 — Pasar a pandas para el análisis exploratorio (solo el conjunto de entrenamiento)**

```python
pdf = ds.filter(F.col("conjunto") == "train").toPandas()
pdf["Baja"] = pdf["label"].map({0: "Se queda", 1: "Se va"})
pdf.describe().T[["mean", "min", "50%", "max"]].round(2)
```

**Celda 5 — Gráfico 1: tasa de baja por plan, canal, dispositivo y país**

```python
fig, ejes = plt.subplots(2, 2, figsize=(14, 9))
for eje, var in zip(ejes.ravel(), ["plan_actual", "canal_adquisicion", "dispositivo_principal", "pais"]):
    tasa = pdf.groupby(var)["label"].mean().sort_values(ascending=False) * 100
    sns.barplot(x=tasa.values, y=tasa.index, ax=eje, hue=tasa.index, legend=False)
    eje.axvline(pdf["label"].mean() * 100, ls="--", c="grey", label="media")
    eje.set(title=f"Tasa de baja a 30 días por{var}", xlabel="% de clientes que se van", ylabel="")
    for i, v in enumerate(tasa.values):
        eje.text(v + 0.2, i, f"{v:.1f}%", va="center")
plt.tight_layout()
plt.savefig(FIG / "01_tasa_baja_segmentos.png", dpi=120)
plt.show()
```

**Celda 6 — Gráfico 2: el consumo cae antes de la baja**

```python
fig, ejes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.boxplot(data=pdf, x="Baja", y="horas_30d", ax=ejes[0], showfliers=False)
ejes[0].set(title="Horas vistas en los últimos 30 días", xlabel="")
sns.boxplot(data=pdf, x="Baja", y="tendencia_consumo", ax=ejes[1], showfliers=False)
ejes[1].axhline(1, ls="--", c="grey")
ejes[1].set(title="Tendencia de consumo (<1 = ve menos que antes)", xlabel="")
pdf["tramo_recencia"] = pd.cut(pdf["dias_desde_ultima_sesion"], [-1, 3, 7, 14, 30, 9999],
                               labels=["0-3", "4-7", "8-14", "15-30", ">30"])
tasa_rec = pdf.groupby("tramo_recencia", observed=True)["label"].mean() * 100
sns.barplot(x=tasa_rec.index.astype(str), y=tasa_rec.values, ax=ejes[2], color="#c44e52")
ejes[2].set(title="Tasa de baja según días sin ver nada", xlabel="días desde la última sesión", ylabel="% bajas")
plt.tight_layout()
plt.savefig(FIG / "02_consumo_vs_baja.png", dpi=120)
plt.show()
```

**Qué debes ver:** los clientes que se van ven una mediana de **menos de 1 hora** en el último mes frente a más de 4 horas de los que se quedan, y su **tendencia de consumo ronda 0,5**: ven la mitad que antes. La tasa de baja pasa del 2,8 % al 15 % cuando el cliente lleva más de 30 días sin ver nada.

**Celda 7 — Gráfico 3: impagos, soporte y subida de precio**

```python
fig, ejes = plt.subplots(1, 3, figsize=(16, 4.5))
for eje, var, titulo in [(ejes[0], "pagos_fallidos_90d", "Pagos fallidos (90 días)"),
                         (ejes[1], "tickets_facturacion_90d", "Tickets de facturación (90 días)"),
                         (ejes[2], "subida_precio_reciente", "Plan Estándar tras la subida de precio")]:
    tasa = pdf.assign(v=pdf[var].clip(upper=2)).groupby("v")["label"].agg(["mean", "size"])
    sns.barplot(x=tasa.index.astype(int).astype(str), y=tasa["mean"] * 100, ax=eje, color="#4c72b0")
    eje.set(title=titulo, xlabel="valor (2 = 2 o más)", ylabel="% bajas",
            ylim=(0, tasa["mean"].max() * 100 * 1.35))
    for i, (m_, n_) in enumerate(zip(tasa["mean"], tasa["size"])):
        eje.text(i, m_ * 100 + 0.3, f"{m_*100:.1f}%\nn={n_:,}", ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig(FIG / "03_pagos_soporte_precio.png", dpi=120)
plt.show()
```

**Celda 8 — Gráfico 4: correlaciones de las variables numéricas con la baja**

```python
num = pdf.select_dtypes("number").drop(columns=["label"]).columns
corr = pdf[list(num) + ["label"]].corr()
plt.figure(figsize=(13, 10))
sns.heatmap(corr, cmap="RdBu_r", center=0, annot=True, fmt=".2f", annot_kws={"size": 7})
plt.title("Matriz de correlación (última fila = correlación con la baja)")
plt.tight_layout()
plt.savefig(FIG / "04_correlaciones.png", dpi=120)
plt.show()
corr["label"].drop("label").sort_values(key=abs, ascending=False).head(10)
```

**Celda 9 — Liberar el clúster**

```python
spark.stop()
```

---

## Sección 7. Pipeline 2 · Entrenamiento y evaluación del modelo

![Imagen](images/practica-26-dengeki-senmetsusen/image-012.png)

### Paso 7.1 · Notebook `06_modelo_churn.ipynb`

**Celda 1 — Sesión, librerías y dataset de características**

```python
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (auc, confusion_matrix, precision_recall_curve, roc_curve)

from pyspark.ml import Pipeline, PipelineModel
from pyspark.ml.classification import GBTClassifier, LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.feature import Imputer, OneHotEncoder, StandardScaler, StringIndexer, VectorAssembler
from pyspark.ml.functions import vector_to_array
from pyspark.ml.tuning import ParamGridBuilder, TrainValidationSplit
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("nebulaplay_06_modelo")
    .config("spark.sql.shuffle.partitions", "12")
    .enableHiveSupport()
    .getOrCreate()
)
BASE = "/opt/datos/nebulaplay"
FIG = Path(BASE) / "figuras"
sns.set_theme(style="whitegrid", palette="deep")

ds = spark.table("nebula_ml.dataset_churn")

CATEGORICAS = ["pais", "canal_adquisicion", "dispositivo_principal", "plan_actual"]
NUMERICAS = ["edad", "antiguedad_dias", "pagos_fallidos_90d", "pagos_fallidos_180d", "importe_medio_eur_90d",
             "horas_30d", "horas_30_90d", "tendencia_consumo", "sesiones_30d", "sesiones_90d",
             "dias_desde_ultima_sesion", "pct_completado_90d", "generos_distintos_90d", "pct_movil_90d",
             "pct_originales_90d", "tickets_90d", "tickets_facturacion_90d", "satisfaccion_media_90d",
             "dias_desde_ultimo_ticket", "valoro_soporte", "plan_bajado_90d", "plan_subido_90d",
             "subida_precio_reciente"]
for c in NUMERICAS:                                    # Imputer y VectorAssembler trabajan con double
    ds = ds.withColumn(c, F.col(c).cast("double"))
print(f"{ds.count():,} clientes ·{len(CATEGORICAS)} categóricas ·{len(NUMERICAS)} numéricas")
```

**Celda 2 — Partición temporal train/test y pesos para el desbalanceo**

```python
train = ds.filter(F.col("conjunto") == "train")     # fotos de marzo a junio
test = ds.filter(F.col("conjunto") == "test")       # foto de julio (fuera de tiempo)

n_pos, n_tot = train.filter("label = 1").count(), train.count()
peso_pos, peso_neg = n_tot / (2 * n_pos), n_tot / (2 * (n_tot - n_pos))
train = train.withColumn("peso", F.when(F.col("label") == 1, peso_pos).otherwise(peso_neg))
train.cache()
print(f"train={n_tot:,} (bajas{n_pos/n_tot:.1%}) · test={test.count():,} "
      f"(bajas{test.filter('label = 1').count()/test.count():.1%})")
print(f"peso de una baja ={peso_pos:.2f} · peso de un cliente que se queda ={peso_neg:.2f}")
```

**Salida esperada:**

```plain text
train=31,602 (bajas 5.5%) · test=8,197 (bajas 4.9%)
peso de una baja = 9.04 · peso de un cliente que se queda = 0.53
```

**Celda 3 — Etapas de preparación comunes (ingeniería de características dentro del Pipeline)**

```python
indexador = StringIndexer(inputCols=CATEGORICAS, outputCols=[c + "_idx" for c in CATEGORICAS],
                          handleInvalid="keep")
codificador = OneHotEncoder(inputCols=[c + "_idx" for c in CATEGORICAS],
                            outputCols=[c + "_ohe" for c in CATEGORICAS], handleInvalid="keep")
imputador = Imputer(inputCols=NUMERICAS, outputCols=[c + "_imp" for c in NUMERICAS], strategy="median")
ensamblador = VectorAssembler(inputCols=[c + "_ohe" for c in CATEGORICAS] + [c + "_imp" for c in NUMERICAS],
                              outputCol="features_raw")
escalador = StandardScaler(inputCol="features_raw", outputCol="features", withMean=True, withStd=True)
preparacion = [indexador, codificador, imputador, ensamblador, escalador]
```

**Celda 4 — Modelo 1 (baseline): regresión logística regularizada**

```python
lr = LogisticRegression(labelCol="label", featuresCol="features", weightCol="peso",
                        maxIter=100, regParam=0.01, elasticNetParam=0.5)
modelo_lr = Pipeline(stages=preparacion + [lr]).fit(train)

eval_roc = BinaryClassificationEvaluator(labelCol="label", rawPredictionCol="rawPrediction", metricName="areaUnderROC")
eval_pr = BinaryClassificationEvaluator(labelCol="label", rawPredictionCol="rawPrediction", metricName="areaUnderPR")
pred_lr = modelo_lr.transform(test)
print(f"Regresión logística · AUC-ROC={eval_roc.evaluate(pred_lr):.3f} · AUC-PR={eval_pr.evaluate(pred_lr):.3f}")
```

La Celda 5 entrena 4 GBT de la rejilla más el definitivo. En el clúster tarda **varios minutos**. Mientras, abre [http://localhost:8080](http://localhost:8080/) y [http://localhost:4040](http://localhost:4040/) para ver cómo se reparten las tareas entre los tres workers.

**Celda 5 — Modelo 2: Gradient Boosted Trees con búsqueda de hiperparámetros**

```python
gbt = GBTClassifier(labelCol="label", featuresCol="features", weightCol="peso", seed=42, stepSize=0.1)
rejilla = (ParamGridBuilder()
           .addGrid(gbt.maxDepth, [3, 5])
           .addGrid(gbt.maxIter, [40, 80])
           .build())
busqueda = TrainValidationSplit(estimator=Pipeline(stages=preparacion + [gbt]),
                                estimatorParamMaps=rejilla, evaluator=eval_pr,
                                trainRatio=0.8, parallelism=2, seed=42)
modelo_busqueda = busqueda.fit(train)
modelo_gbt = modelo_busqueda.bestModel

for params, metrica in zip(rejilla, modelo_busqueda.validationMetrics):
    print({p.name: v for p, v in params.items()}, f"AUC-PR validación={metrica:.3f}")
mejor = modelo_gbt.stages[-1]
print(f"Mejor GBT: maxDepth={mejor.getMaxDepth()} · maxIter={mejor.getMaxIter()}")

pred_gbt = modelo_gbt.transform(test)
print(f"GBT · AUC-ROC={eval_roc.evaluate(pred_gbt):.3f} · AUC-PR={eval_pr.evaluate(pred_gbt):.3f}")
```

**Salida esperada** (aproximada):

```plain text
Regresión logística · AUC-ROC=0.821 · AUC-PR=0.212
{'maxDepth': 3, 'maxIter': 40} AUC-PR validación=0.269
{'maxDepth': 3, 'maxIter': 80} AUC-PR validación=0.262
{'maxDepth': 5, 'maxIter': 40} AUC-PR validación=0.242
{'maxDepth': 5, 'maxIter': 80} AUC-PR validación=0.230
Mejor GBT: maxDepth=3 · maxIter=40
GBT · AUC-ROC=0.843 · AUC-PR=0.271
```

**Celda 6 — Probabilidades a pandas y tabla comparativa de métricas**

```python
def a_pandas(pred):
    return (pred.select("cliente_id", "label", "prediction",
                        vector_to_array("probability")[1].alias("prob"))
                .toPandas())

res = {"Regresión logística": a_pandas(pred_lr), "GBT": a_pandas(pred_gbt)}

def metricas(df, nombre, umbral=0.5):
    y, p = df["label"], df["prob"]
    pred = (p >= umbral).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    fpr, tpr, _ = roc_curve(y, p)
    prec, rec, _ = precision_recall_curve(y, p)
    top10 = df.nlargest(int(len(df) * 0.10), "prob")
    return {"modelo": nombre, "auc_roc": auc(fpr, tpr), "auc_pr": auc(rec, prec),
            "precision": tp / (tp + fp), "recall": tp / (tp + fn), "f1": 2 * tp / (2 * tp + fp + fn),
            "precision_top10": top10["label"].mean(), "recall_top10": top10["label"].sum() / y.sum(),
            "lift_top10": top10["label"].mean() / y.mean()}

tabla = pd.DataFrame([metricas(d, n) for n, d in res.items()]).set_index("modelo").round(3)
tabla
```

**Salida esperada** (aproximada):

| modelo | auc_roc | auc_pr | precision | recall | f1 | precision_top10 | recall_top10 | lift_top10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Regresión logística | 0.821 | 0.215 | 0.122 | 0.780 | 0.211 | 0.200 | 0.410 | 4.1 |
| GBT | 0.843 | 0.273 | 0.140 | 0.740 | 0.236 | 0.237 | 0.485 | 4.9 |

**Cómo leer las métricas:**

![Imagen](images/practica-26-dengeki-senmetsusen/image-013.png)

**Celda 7 — Gráfico 5: curvas ROC y Precision-Recall de los dos modelos**

```python
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5.5))
for nombre, d in res.items():
    fpr, tpr, _ = roc_curve(d["label"], d["prob"])
    a1.plot(fpr, tpr, lw=2, label=f"{nombre} (AUC={auc(fpr, tpr):.3f})")
    prec, rec, _ = precision_recall_curve(d["label"], d["prob"])
    a2.plot(rec, prec, lw=2, label=f"{nombre} (AUC-PR={auc(rec, prec):.3f})")
a1.plot([0, 1], [0, 1], "--", c="grey", label="Azar")
a1.set(title="Curva ROC", xlabel="Tasa de falsos positivos", ylabel="Tasa de verdaderos positivos")
a2.axhline(res["GBT"]["label"].mean(), ls="--", c="grey", label="Azar (tasa de bajas)")
a2.set(title="Curva Precision-Recall", xlabel="Recall (bajas detectadas)", ylabel="Precisión")
a1.legend(); a2.legend()
plt.tight_layout()
plt.savefig(FIG / "05_roc_pr.png", dpi=120)
plt.show()
```

**Celda 8 — Gráfico 6: matriz de confusión y distribución de probabilidades (GBT)**

```python
d = res["GBT"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5))
cm = confusion_matrix(d["label"], (d["prob"] >= 0.5).astype(int))
sns.heatmap(cm, annot=True, fmt=",d", cmap="Blues", cbar=False, ax=a1,
            xticklabels=["Predice: se queda", "Predice: se va"], yticklabels=["Real: se queda", "Real: se va"])
a1.set_title("Matriz de confusión (umbral 0,5)")
sns.histplot(data=d.assign(Real=d["label"].map({0: "Se queda", 1: "Se va"})), x="prob", hue="Real",
             bins=40, stat="density", common_norm=False, element="step", ax=a2)
a2.axvline(0.5, ls="--", c="grey")
a2.set(title="Probabilidad de baja según el resultado real", xlabel="probabilidad estimada")
plt.tight_layout()
plt.savefig(FIG / "06_confusion_probabilidades.png", dpi=120)
plt.show()
```

**Celda 9 — Gráfico 7: importancia de las variables (GBT)**

```python
attrs = pred_gbt.schema["features_raw"].metadata["ml_attr"]["attrs"]
nombres = {a["idx"]: a["name"] for grupo in attrs.values() for a in grupo}
imp = pd.Series(mejor.featureImportances.toArray(), index=[nombres[i] for i in range(len(nombres))])
imp.index = imp.index.str.replace("_imp$", "", regex=True).str.replace("_ohe_", " = ", regex=False)
top = imp.sort_values(ascending=False).head(15)
plt.figure(figsize=(10, 6))
sns.barplot(x=top.values, y=top.index, color="#4c72b0")
plt.title("Las 15 variables más importantes para el GBT")
plt.xlabel("importancia relativa")
plt.ylabel("")
plt.tight_layout()
plt.savefig(FIG / "07_importancia_variables.png", dpi=120)
plt.show()
```

**Qué debes ver:** dominan las variables de **consumo reciente** (`horas_30d`, `tendencia_consumo`), la **antigüedad**, los **pagos fallidos**, la **satisfacción con el soporte** y la **subida de precio**. Coinciden con lo que se intuía en el análisis exploratorio. Un modelo cuyas variables importantes tienen sentido de negocio es un modelo en el que se puede confiar.

**Celda 10 — Gráfico 8: curva de ganancia (¿a quién llama el equipo de retención?)**

```python
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5))
for nombre, d in res.items():
    o = d.sort_values("prob", ascending=False).reset_index(drop=True)
    pct_clientes = np.arange(1, len(o) + 1) / len(o) * 100
    pct_bajas = o["label"].cumsum() / o["label"].sum() * 100
    a1.plot(pct_clientes, pct_bajas, lw=2, label=nombre)
a1.plot([0, 100], [0, 100], "--", c="grey", label="Azar")
a1.axvline(10, ls=":", c="red")
a1.set(title="Curva de ganancia acumulada", xlabel="% de clientes contactados (de más a menos riesgo)",
       ylabel="% de bajas capturadas")
a1.legend()
o = res["GBT"].copy()
o["decil"] = pd.qcut(o["prob"].rank(method="first", ascending=False), 10, labels=range(1, 11))
tasa_decil = o.groupby("decil", observed=True)["label"].mean() * 100
sns.barplot(x=tasa_decil.index.astype(str), y=tasa_decil.values, ax=a2, color="#c44e52")
a2.axhline(o["label"].mean() * 100, ls="--", c="grey", label="media")
a2.set(title="Tasa real de baja por decil de riesgo (GBT)", xlabel="decil (1 = más riesgo)", ylabel="% bajas")
a2.legend()
plt.tight_layout()
plt.savefig(FIG / "08_ganancia_deciles.png", dpi=120)
plt.show()
print(f"Contactando al 10 % con más riesgo se capturan el{tabla.loc['GBT', 'recall_top10']:.0%} de las bajas "
      f"(lift ×{tabla.loc['GBT', 'lift_top10']:.1f}).")
```

---

## Sección 8. Pipeline 2 · Guardar el modelo, scoring y página «Riesgo de baja»

**Celda 11 — Guardar el modelo, las métricas y volver a cargarlo**

```python
RUTA_MODELO = f"{BASE}/modelos/churn_gbt"
modelo_gbt.write().overwrite().save(RUTA_MODELO)
Path(f"{BASE}/modelos").mkdir(parents=True, exist_ok=True)
tabla.reset_index().to_json(f"{BASE}/modelos/metricas.json", orient="records", indent=2, force_ascii=False)
spark.createDataFrame(tabla.reset_index()).write.mode("overwrite").saveAsTable("nebula_ml.metricas_modelos")

modelo = PipelineModel.load(RUTA_MODELO)            # así lo cargaría un proceso de scoring en producción
print("Modelo cargado:", [type(s).__name__ for s in modelo.stages])
```

**Celda 12 — Scoring de los clientes activos a 31/08/2026 y exportación a Power BI**

```python
sc = spark.table("nebula_ml.dataset_scoring")
for c in NUMERICAS:
    sc = sc.withColumn(c, F.col(c).cast("double"))
w = Window.orderBy(F.desc("prob_baja"))
scoring = (modelo.transform(sc)
    .withColumn("prob_baja", F.round(vector_to_array("probability")[1], 4))
    .withColumn("percentil_riesgo", F.round(100 * (1 - F.percent_rank().over(w)), 1))
    .withColumn("segmento_riesgo", F.when(F.col("percentil_riesgo") >= 90, "Alto")
                                    .when(F.col("percentil_riesgo") >= 70, "Medio").otherwise("Bajo"))
    .select("cliente_id", "fecha_corte", "pais", "plan_actual", "canal_adquisicion", "dispositivo_principal",
            "antiguedad_dias", "horas_30d", "tendencia_consumo", "dias_desde_ultima_sesion",
            "pagos_fallidos_90d", "tickets_90d", "importe_medio_eur_90d",
            "prob_baja", "percentil_riesgo", "segmento_riesgo"))
scoring.write.mode("overwrite").saveAsTable("nebula_ml.scoring_churn")

pdf_sc = spark.table("nebula_ml.scoring_churn").toPandas()
pdf_sc.to_csv(f"{BASE}/powerbi/riesgo_churn.csv", index=False, encoding="utf-8-sig")
resumen = pdf_sc.groupby("segmento_riesgo").agg(clientes=("cliente_id", "count"),
                                                prob_media=("prob_baja", "mean"))
print(resumen.round(3))
print("📄 powerbi/riesgo_churn.csv listo para Power BI")
```

**Salida esperada** (aproximada):

```plain text
                 clientes  prob_media
segmento_riesgo
Alto                  843       0.812
Bajo                 5851       0.194
Medio                1674       0.586
📄 powerbi/riesgo_churn.csv listo para Power BI
```

> **Las probabilidades no están calibradas.** Con pesos de clase, el modelo exagera las probabilidades: una `prob_baja` de 0,82 **no** significa un 82 % real de irse. Por eso los segmentos se definen por **percentil** (Alto = 10 % con más riesgo, Medio = siguiente 20 %) y no por la probabilidad en bruto.

**Celda 13 — Liberar el clúster**

```python
train.unpersist()
spark.stop()
```

### Paso 8.1 · Página 3 «Riesgo de baja» en Power BI

4. **Obtener datos → Texto/CSV** → `powerbi\riesgo_churn.csv` → **Cargar**.
5. Crea estas medidas en la tabla `riesgo_churn`:
```plain text
Clientes en riesgo alto = CALCULATE ( COUNTROWS ( riesgo_churn ), riesgo_churn[segmento_riesgo] = "Alto" )
```

```plain text
MRR en riesgo alto =
CALCULATE ( SUM ( riesgo_churn[importe_medio_eur_90d] ), riesgo_churn[segmento_riesgo] = "Alto" )
```

6. Crea la página con estos visuales:
| Visual | Configuración |
| --- | --- |
| 2 **tarjetas** | `Clientes en riesgo alto` (≈ 840) y `MRR en riesgo alto` (≈ 8.300 € al mes, formato Moneda) |
| **Gráfico de columnas apiladas** | Eje X: `pais` · Eje Y: recuento de `cliente_id` · Leyenda: `segmento_riesgo` |
| **Gráfico de barras** | Eje Y: `plan_actual` · Eje X: `prob_baja` (Promedio) |
| **Gráfico de dispersión** | Eje X: `horas_30d` · Eje Y: `prob_baja` · Leyenda: `segmento_riesgo` · Detalles: `cliente_id` |
| **Tabla** «Lista de llamadas del equipo de retención» | `cliente_id`, `pais`, `plan_actual`, `dias_desde_ultima_sesion`, `pagos_fallidos_90d`, `prob_baja`. Filtro: `segmento_riesgo` = Alto. Ordenada por `prob_baja` descendente |

Guarda el `.pbix` y haz la captura de la página 3.

---

## Sección 9. Entrega y comprobaciones finales

### Qué entregar

7. Los 6 notebooks ejecutados de principio a fin (`notebooks\nebulaplay\*.ipynb`), con sus salidas.
8. `Dashboard_NebulaPlay.pbix` y una captura de cada una de sus 3 páginas.
9. La carpeta `datos\nebulaplay\figuras` con los 8 gráficos.
10. `datos\nebulaplay\modelos\metricas.json`.
11. Un párrafo de conclusiones para dirección. Debe responder a dos preguntas: **¿compensó la subida de precio?** (compara el MRR ganado con las bajas extra de marzo a mayo) y **¿qué haría con la lista de clientes de riesgo alto?**
### Comprobación del catálogo

En un notebook nuevo (Python 3), y **con los demás notebooks cerrados**:

```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("comprobacion").enableHiveSupport().getOrCreate()
for db in ["nebula_bronze", "nebula_silver", "nebula_gold", "nebula_ml"]:
    tablas = [t.name for t in spark.catalog.listTables(db)]
    print(f"{db:<14}{len(tablas)} tablas:{', '.join(tablas)}")
spark.stop()
```

**Salida esperada:**

```plain text
nebula_bronze  6 tablas: clientes, contenidos, pagos, tickets, tipos_cambio, visualizaciones
nebula_silver  7 tablas: clientes, contenidos, informe_calidad, pagos, tickets, tipos_cambio, visualizaciones
nebula_gold    7 tablas: bajas_detalle, cohortes_retencion, engagement, kpi_mensual, kpi_pais_plan, ranking_contenidos, soporte
nebula_ml      4 tablas: dataset_churn, dataset_scoring, metricas_modelos, scoring_churn
```

---

