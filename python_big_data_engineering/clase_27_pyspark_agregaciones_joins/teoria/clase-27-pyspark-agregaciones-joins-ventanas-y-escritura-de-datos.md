# 📋Clase 27 - PySpark: Agregaciones, joins, ventanas y escritura de datos

---

## Sección 0. Preparar el entorno de trabajo

> En la Clase 26 solo se leían ficheros. En esta clase, además, se crean **tablas con nombre** (Sección 8) que tienen que seguir existiendo en las sesiones siguientes. Para eso Spark necesita un **catálogo persistente**: un sitio donde guardar el nombre de cada tabla, su esquema y dónde están sus ficheros.

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-001.png)

---

---

### Paso previo solo para el Tutorial 1 (una única vez)

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-002.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-003.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-004.png)

---

### Celda de configuración común

> Es la **primera celda** del notebook. Se ejecuta **siempre antes** que las demás, y de nuevo después de reiniciar el kernel.

```python
import os
from pathlib import Path

# 1. Detectar el entorno
if "DATABRICKS_RUNTIME_VERSION" in os.environ:
    ENTORNO = "databricks"
elif Path("/opt/datos").is_dir():
    ENTORNO = "docker"            # contenedor jupyter del Tutorial 2
else:
    ENTORNO = "local"             # Spark local del Tutorial 1

# 2. Carpeta base de los datos (fuera de Databricks)
if ENTORNO == "docker":
    BASE = "/opt/datos"
elif os.name == "nt":
    BASE = "C:/SparkLocal/workspace/datos"
else:
    BASE = str(Path.home() / "spark_datos")                    # por si alguien usa Linux o macOS

# 3. SparkSession: en Databricks ya existe; en los otros dos se crea con el catálogo de Hive
if ENTORNO != "databricks":
    from pyspark.sql import SparkSession

    builder = SparkSession.builder.appName("clase_27").enableHiveSupport()
    if ENTORNO == "local":
        builder = (
            builder.master("local[*]")
            .config("spark.sql.warehouse.dir", f"{BASE}/warehouse")
            .config("spark.hadoop.javax.jdo.option.ConnectionURL",
                    f"jdbc:derby:;databaseName={BASE}/metastore/metastore_db;create=true")
        )
        if os.name == "nt":       # Windows: caché de JARs y carpeta temporal de Hive del Tutorial 1
            builder = (
                builder.config("spark.jars.ivy", "C:/SparkLocal/tools/cache/ivy2")
                .config("spark.hadoop.hive.exec.scratchdir", "C:/SparkLocal/tmp/hive")
            )
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    spark.conf.set("spark.sql.repl.eagerEval.enabled", True)

# 4. Base de datos de las tablas (BD) y carpeta de ficheros de la clase (RUTA)
if ENTORNO == "databricks":
    spark.sql("CREATE SCHEMA IF NOT EXISTS workspace.clase_27")
    spark.sql("CREATE VOLUME IF NOT EXISTS workspace.clase_27.datos")
    BD = "workspace.clase_27"
    RUTA = "/Volumes/workspace/clase_27/datos"
else:
    spark.sql("CREATE DATABASE IF NOT EXISTS clase_27")
    BD = "clase_27"
    RUTA = f"{BASE}/clase_27"

Path(RUTA).mkdir(parents=True, exist_ok=True)

print("Entorno:", ENTORNO)
print("Versión de Spark:", spark.version)
print("Carpeta de datos:", RUTA)
print("Base de datos de las tablas:", BD)
if ENTORNO != "databricks":
    print("Catálogo:", spark.conf.get("spark.sql.catalogImplementation"))
```

**Salida esperada** (una de las tres):

```plain text
# Databricks Serverless
Entorno: databricks
Versión de Spark: 4.x.x        (la que tenga Databricks en ese momento)
Carpeta de datos: /Volumes/workspace/clase_27/datos
Base de datos de las tablas: workspace.clase_27

# Tutorial 1: Spark local en Windows
Entorno: local
Versión de Spark: 4.1.4
Carpeta de datos: C:/SparkLocal/workspace/datos/clase_27
Base de datos de las tablas: clase_27
Catálogo: hive

# Tutorial 2: clúster Docker
Entorno: docker
Versión de Spark: 4.1.4
Carpeta de datos: /opt/datos/clase_27
Base de datos de las tablas: clase_27
Catálogo: hive
```

---

**Highlights:**

1. **`enableHiveSupport()`** activa el catálogo de Hive en local y en Docker. En Docker, su configuración (Derby y `warehouse`) ya está en `spark-defaults.conf` (Tutorial 2, Sección 5). En local se indica en la propia celda: `spark.sql.warehouse.dir` es la carpeta de los datos de las tablas y `javax.jdo.option.ConnectionURL` es la base de datos **Derby** donde se guarda el catálogo.
2. **`Catálogo: hive`** confirma que la sesión usa el catálogo persistente. Si sale `in-memory`, el kernel ya tenía una sesión creada **sin** Hive (por ejemplo, porque se ejecutó antes la celda de la Clase 26): reinicia el kernel (**Kernel → Restart Kernel**) y ejecuta de nuevo esta celda. `getOrCreate()` no cambia una sesión que ya existe.
3. **Derby admite una sola sesión a la vez.** Si otro notebook tiene abierta una sesión con `enableHiveSupport()`, ejecuta `spark.stop()` en él antes de empezar. Si no, la celda falla con un error que menciona `metastore_db` o `XSDB6`.
4. **Databricks.** Se crean el esquema `clase_27` dentro del catálogo `workspace` y, dentro de él, el volumen `datos`. Así las tablas y los ficheros de la clase quedan juntos en **Catalog** → `workspace` → `clase_27`. En Unity Catalog los nombres tienen **tres niveles**: `catalogo.esquema.tabla`.
5. **Local en Windows.** `hive.exec.scratchdir` lleva la carpeta temporal de Hive a `C:\SparkLocal\tmp\hive`, la del paso previo. Si aparece el error `The root scratch dir ... should be writable`, repite el comando `winutils.exe chmod` del paso previo y reinicia el kernel. Es normal que aparezca un fichero `derby.log` junto al notebook.
6. `BD` se usa con f-strings: `f"{BD}.tarifas_envio"` es `workspace.clase_27.tarifas_envio` en Databricks y `clase_27.tarifas_envio` en local y en Docker. Igual que `RUTA`, es lo que permite que el mismo código funcione en los tres entornos.
7. **Al terminar de trabajar** en local o en Docker, ejecuta la celda final de la Sección 9 (`spark.stop()`). Además de liberar los núcleos, libera el catálogo para otros notebooks.
---

## Sección 1. Agregaciones sobre todo el DataFrame

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-005.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-006.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F

df.agg(
    F.count("*").alias("filas"),
    F.sum("importe").alias("total"),
    F.round(F.avg("importe"), 2).alias("media"),
)

df.select(F.max("importe"))                         # también funciona con select()
df.agg(F.sum("importe")).first()[0]                 # valor como número de Python

F.coalesce(F.col("x"), F.lit(0))                    # NULL -> 0
```

---

### Ejemplo 1.1 · Resumen del día de una cadena de ferreterías

> **Enunciado**
> Una cadena de ferreterías de Aragón quiere un resumen de los tickets del día: número de tickets, unidades vendidas, facturación, ticket medio, ticket más bajo y más alto, y cuántos productos distintos se han vendido. Después necesita la facturación como número de Python para enviarla en un informe, y cuántas tiendas han vendido algo.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

ventas = spark.createDataFrame(
    [("T-001", "Zaragoza", "Taladro percutor", 1, 89.90),
     ("T-002", "Zaragoza", "Tornillería surtida", 4, 6.50),
     ("T-003", "Huesca", "Taladro percutor", 2, 89.90),
     ("T-004", "Teruel", "Escalera de aluminio", 1, 74.00),
     ("T-005", "Huesca", "Pintura plástica 15 L", 3, 42.75),
     ("T-006", "Zaragoza", "Escalera de aluminio", 1, 74.00)],
    "ticket STRING, tienda STRING, producto STRING, unidades INT, precio DOUBLE",
).withColumn("importe", F.round(col("unidades") * col("precio"), 2))

resumen = ventas.agg(
    F.count("*").alias("tickets"),
    F.sum("unidades").alias("unidades"),
    F.round(F.sum("importe"), 2).alias("facturacion"),
    F.round(F.avg("importe"), 2).alias("ticket_medio"),
    F.min("importe").alias("ticket_min"),
    F.max("importe").alias("ticket_max"),
    F.countDistinct("producto").alias("productos"),
)
resumen.show()

fila = resumen.first()
print("Facturación total:", fila.facturacion, "€")
print("Tiendas con ventas:", ventas.select(F.countDistinct("tienda")).first()[0])
```

**Salida esperada:**

```plain text
+-------+--------+-----------+------------+----------+----------+---------+
|tickets|unidades|facturacion|ticket_medio|ticket_min|ticket_max|productos|
+-------+--------+-----------+------------+----------+----------+---------+
|      6|      12|     571.95|       95.33|      26.0|     179.8|        4|
+-------+--------+-----------+------------+----------+----------+---------+

Facturación total: 571.95 €
Tiendas con ventas: 3
```

---

**Highlights:**

8. `agg()` sin `groupBy()` resume **todo** el DataFrame: el resultado tiene **una sola fila**, con una columna por cada función.
9. `alias()` es imprescindible: sin él, las columnas se llamarían `count(1)`, `sum(unidades)`, `round(avg(importe), 2)`…
10. `F.sum("unidades")` devuelve `12` como **entero**, porque la columna es `INT`. `F.avg()` siempre devuelve un `double`.
11. El ticket más bajo es T-002 (4 × 6,50 = 26 €) y el más alto, T-003 (2 × 89,90 = 179,80 €).
12. `countDistinct("producto")` da 4: el taladro y la escalera aparecen dos veces cada uno, pero se cuentan una sola vez.
13. `resumen.first()` trae la única fila a Python como un `Row`, y `fila.facturacion` es ya un `float` normal. `first()[0]` toma el primer valor por posición.
---

### Ejemplo 1.2 · Los nulos en las agregaciones: encuestas de satisfacción

> **Enunciado:**
Una cadena hotelera envía una encuesta de satisfacción (puntuación de 0 a 10) a los clientes al terminar su estancia. No todos responden: las encuestas sin respuesta tienen la puntuación a `NULL`. Dirección pregunta cuál es la puntuación media, y el equipo de datos comprueba cómo afectan los nulos a cada función.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

encuestas = spark.createDataFrame(
    [("E-1", "Madrid", 9), ("E-2", "Madrid", None), ("E-3", "Sevilla", 7),
     ("E-4", "Sevilla", None), ("E-5", "Bilbao", 10), ("E-6", "Madrid", 6)],
    "encuesta STRING, hotel STRING, puntuacion INT",
)

encuestas.agg(
    F.count("*").alias("enviadas"),
    F.count("puntuacion").alias("respondidas"),
    F.sum("puntuacion").alias("suma_puntos"),
    F.round(F.avg("puntuacion"), 2).alias("media_respondidas"),
    F.round(F.avg(F.coalesce(col("puntuacion"), F.lit(0))), 2).alias("media_nulos_como_0"),
).show()
```

**Salida esperada:**

```plain text
+--------+-----------+-----------+-----------------+------------------+
|enviadas|respondidas|suma_puntos|media_respondidas|media_nulos_como_0|
+--------+-----------+-----------+-----------------+------------------+
|       6|          4|         32|              8.0|              5.33|
+--------+-----------+-----------+-----------------+------------------+
```

---

**Highlights:**

14. `count("*")` cuenta las **6 filas**; `count("puntuacion")` solo las **4 con valor**. La diferencia es el número de encuestas sin respuesta.
15. `avg()` **ignora los nulos**: 32 puntos entre 4 respuestas = 8,0. No divide entre 6.
16. Con `coalesce()`, cada `NULL` se convierte en 0 y la media pasa a ser 32 / 6 = 5,33.
17. Las dos medias son correctas, pero responden a **preguntas distintas**: «¿qué nota ponen los que responden?» frente a «¿qué nota tendríamos si quien no responde pusiera un 0?». Antes de agregar una columna con nulos hay que decidir cuál de las dos se necesita.
18. El resultado se muestra directamente con `.show()` encadenado a `agg()`: no hace falta guardarlo en una variable si solo se va a ver.
---

## Sección 2. Agrupar con `groupBy()`

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-007.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-008.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-009.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-010.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-011.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

(df
 .filter(...)                                   # WHERE
 .groupBy("col1", "col2")                       # GROUP BY
 .agg(F.sum("x").alias("total"),
      F.count("*").alias("filas"))
 .filter(col("total") > 100)                    # HAVING
 .orderBy(col("total").desc()))                 # ORDER BY

df.groupBy("col1").count()                      # atajo: columna "count"
F.array_sort(F.collect_set("col"))              # valores distintos del grupo, ordenados
```

---

### Ejemplo 2.1 · Facturación por canal de una tienda de cosmética

> **Enunciado**
> Una marca de cosmética vende por su web, por su app y en sus tiendas físicas. El equipo de marketing quiere saber, para cada canal, cuántos pedidos hay, cuánto se ha facturado y cuál es el ticket medio, ordenado de mayor a menor facturación. También quiere el número de pedidos por canal en orden alfabético, con el atajo `count()`.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

pedidos = spark.createDataFrame(
    [("P-01", "web", 45.90), ("P-02", "app", 120.00), ("P-03", "web", 32.50),
     ("P-04", "tienda", 210.00), ("P-05", "app", 58.40), ("P-06", "web", 99.99),
     ("P-07", "app", 15.00), ("P-08", "tienda", 64.30)],
    "pedido STRING, canal STRING, importe DOUBLE",
)

por_canal = (
    pedidos
    .groupBy("canal")
    .agg(
        F.count("*").alias("pedidos"),
        F.round(F.sum("importe"), 2).alias("facturacion"),
        F.round(F.avg("importe"), 2).alias("ticket_medio"),
    )
    .orderBy(col("facturacion").desc())
)
por_canal.show()

print("Columnas del resultado:", por_canal.columns)
pedidos.groupBy("canal").count().orderBy("canal").show()
```

**Salida esperada:**

```plain text
+------+-------+-----------+------------+
| canal|pedidos|facturacion|ticket_medio|
+------+-------+-----------+------------+
|tienda|      2|      274.3|      137.15|
|   app|      3|      193.4|       64.47|
|   web|      3|     178.39|       59.46|
+------+-------+-----------+------------+

Columnas del resultado: ['canal', 'pedidos', 'facturacion', 'ticket_medio']
+------+-----+
| canal|count|
+------+-----+
|   app|    3|
|tienda|    2|
|   web|    3|
+------+-----+
```

---

**Highlights:**

19. El resultado tiene **una fila por canal**, y sus columnas son la de agrupación (`canal`) más las agregadas.
20. La tienda física tiene menos pedidos (2) pero la mayor facturación: 210 + 64,30 = 274,30 €. El ticket medio muestra que sus pedidos son mucho más grandes.
21. `groupBy("canal").count()` es un atajo que crea una columna llamada **`count`**. Si se quiere otro nombre, hay que usar `agg(F.count("*").alias(...))` o renombrarla después.
22. Las dos consultas llevan `orderBy()`. Sin él, el orden de los grupos podría cambiar de una ejecución a otra, y también de un entorno a otro.
23. En local y en Docker, la pestaña **Jobs** de la Spark UI (`http://localhost:4040`) muestra que cada `show()` de esta celda tiene más de un stage: el shuffle del `groupBy()` separa la fase que lee las filas de la que calcula los totales. En Databricks se ve en el perfil de la consulta, en **See performance**.
---

### Ejemplo 2.2 · Agrupar por varias columnas, filtrar antes y después

> **Enunciado**
> Un distribuidor de material de oficina analiza sus líneas de venta por región y categoría. Las líneas **devueltas** no deben contar. Del resultado, solo interesan los grupos que facturan **800 € o más**.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

lineas = spark.createDataFrame(
    [("Norte", "Papel", 420.0, False), ("Norte", "Papel", 380.0, False),
     ("Norte", "Mobiliario", 1350.0, False), ("Sur", "Papel", 260.0, True),
     ("Sur", "Mobiliario", 890.0, False), ("Sur", "Mobiliario", 640.0, False),
     ("Este", "Tecnología", 2100.0, False), ("Este", "Papel", 95.0, False),
     ("Este", "Tecnología", 450.0, True)],
    "region STRING, categoria STRING, importe DOUBLE, devuelto BOOLEAN",
)

resultado = (
    lineas
    .filter(~col("devuelto"))                              # antes de agrupar (WHERE)
    .groupBy("region", "categoria")
    .agg(F.count("*").alias("lineas"), F.sum("importe").alias("facturacion"))
    .filter(col("facturacion") >= 800)                      # después de agrupar (HAVING)
    .orderBy("region", "categoria")
)
resultado.show()
```

**Salida esperada:**

```plain text
+------+----------+------+-----------+
|region| categoria|lineas|facturacion|
+------+----------+------+-----------+
|  Este|Tecnología|     1|     2100.0|
| Norte|Mobiliario|     1|     1350.0|
| Norte|     Papel|     2|      800.0|
|   Sur|Mobiliario|     2|     1530.0|
+------+----------+------+-----------+
```

---

**Highlights:**

24. El **primer** `filter()` actúa sobre las **líneas** (como `WHERE`): quita la línea de papel devuelta en el Sur y la de tecnología devuelta en el Este, **antes** de calcular nada.
25. El **segundo** `filter()` actúa sobre los **grupos** ya agregados (como `HAVING`): puede usar la columna `facturacion`, que solo existe después de `agg()`.
26. `~col("devuelto")` niega una columna booleana: se queda con las filas en las que `devuelto` es `false`.
27. Norte-Papel suma exactamente 800 € (420 + 380) y aparece porque la condición es `>=`. Este-Papel (95 €) desaparece.
28. Sur-Papel **no aparece en ningún paso**: su única línea estaba devuelta, así que el grupo ni siquiera llega a formarse.
29. Este-Tecnología muestra **1 línea**, no 2: la de 450 € estaba devuelta y el primer `filter()` la quitó antes de agrupar.
---

### Ejemplo 2.3 · La cartera de productos de cada cliente de un banco

> **Enunciado**
> El área comercial de un banco quiere ver, para cada cliente, qué productos tiene contratados, para detectar a los que tienen **tres o más productos distintos** y ofrecerles un plan de vinculación. Un mismo cliente puede tener dos tarjetas del mismo tipo.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

contratos = spark.createDataFrame(
    [("CL-1", "cuenta"), ("CL-1", "tarjeta"), ("CL-1", "hipoteca"), ("CL-1", "tarjeta"),
     ("CL-2", "cuenta"), ("CL-3", "cuenta"), ("CL-3", "fondo"), ("CL-3", "tarjeta")],
    "cliente STRING, producto STRING",
)

carteras = (
    contratos
    .groupBy("cliente")
    .agg(
        F.count("*").alias("contratos"),
        F.array_sort(F.collect_list("producto")).alias("todos"),
        F.array_sort(F.collect_set("producto")).alias("distintos"),
    )
    .withColumn("num_distintos", F.size(col("distintos")))
    .orderBy("cliente")
)
carteras.show(truncate=False)
print("Clientes con 3 o más productos:",
      [f.cliente for f in carteras.filter(col("num_distintos") >= 3).collect()])
```

**Salida esperada:**

```plain text
+-------+---------+------------------------------------+---------------------------+-------------+
|cliente|contratos|todos                               |distintos                  |num_distintos|
+-------+---------+------------------------------------+---------------------------+-------------+
|CL-1   |4        |[cuenta, hipoteca, tarjeta, tarjeta]|[cuenta, hipoteca, tarjeta]|3            |
|CL-2   |1        |[cuenta]                            |[cuenta]                   |1            |
|CL-3   |3        |[cuenta, fondo, tarjeta]            |[cuenta, fondo, tarjeta]   |3            |
+-------+---------+------------------------------------+---------------------------+-------------+

Clientes con 3 o más productos: ['CL-1', 'CL-3']
```

---

**Highlights:**

30. `collect_list()` reúne **todos** los valores del grupo en un array, con repetidos: CL-1 tiene dos tarjetas.
31. `collect_set()` reúne solo los valores **distintos**: la segunda tarjeta de CL-1 desaparece.
32. `array_sort()` ordena el array. Sin él, los productos podrían salir en otro orden en cada ejecución, porque las filas de un grupo vienen de particiones distintas.
33. `F.size()` cuenta los elementos de un array. Se aplica **después** de agrupar, sobre la columna `distintos`.
34. Una columna de tipo array se muestra entre corchetes. Es la misma estructura que en la lectura de JSON de la Clase 26 (Ejemplo 4.3).
35. `collect_list()` y `collect_set()` traen todos los valores de un grupo a una sola fila. Con grupos de millones de valores el array sería enorme: se usan con grupos pequeños.
---

## Sección 3. Agregaciones condicionales y tablas dinámicas

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-012.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-013.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-014.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

df.groupBy("grupo").agg(
    F.sum(F.when(col("estado") == "ok", 1).otherwise(0)).alias("n_ok"),
    F.avg(F.when(col("estado") == "ok", col("tiempo"))).alias("tiempo_medio_ok"),
)

df.groupBy("fila").pivot("columna", ["v1", "v2", "v3"]).agg(F.sum("valor"))

df.fillna(0)                          # NULL -> 0 en todas las columnas numéricas
df.fillna(0, subset=["a", "b"])       # solo en algunas columnas
```

---

### Ejemplo 3.1 · Informe de tickets de soporte por equipo

> **Enunciado**
El departamento de sistemas de una empresa de distribución tiene tres equipos de soporte. Para la reunión semanal necesita, **en una sola tabla**: total de tickets, tickets abiertos, tickets críticos, horas medias de resolución **de los cerrados** y porcentaje de tickets resueltos.

---

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

tickets = spark.createDataFrame(
    [("S-01", "Redes", "cerrada", "alta", 4.0), ("S-02", "Redes", "abierta", "critica", None),
     ("S-03", "Redes", "cerrada", "media", 10.0), ("S-04", "Correo", "cerrada", "baja", 2.0),
     ("S-05", "Correo", "abierta", "media", None), ("S-06", "Correo", "abierta", "critica", None),
     ("S-07", "ERP", "cerrada", "critica", 18.0), ("S-08", "ERP", "cerrada", "alta", 6.0)],
    "ticket STRING, equipo STRING, estado STRING, prioridad STRING, horas_resolucion DOUBLE",
)

informe = (
    tickets
    .groupBy("equipo")
    .agg(
        F.count("*").alias("total"),
        F.sum(F.when(col("estado") == "abierta", 1).otherwise(0)).alias("abiertas"),
        F.sum(F.when(col("prioridad") == "critica", 1).otherwise(0)).alias("criticas"),
        F.round(F.avg(F.when(col("estado") == "cerrada", col("horas_resolucion"))), 1)
         .alias("horas_medias_cierre"),
    )
    .withColumn("pct_resueltas", F.round((col("total") - col("abiertas")) / col("total") * 100, 1))
    .orderBy("equipo")
)
informe.show()
```

**Salida esperada:**

```plain text
+------+-----+--------+--------+-------------------+-------------+
|equipo|total|abiertas|criticas|horas_medias_cierre|pct_resueltas|
+------+-----+--------+--------+-------------------+-------------+
|Correo|    3|       2|       1|                2.0|         33.3|
|   ERP|    2|       0|       1|               12.0|        100.0|
| Redes|    3|       1|       1|                7.0|         66.7|
+------+-----+--------+--------+-------------------+-------------+
```

---

**Highlights:**

36. Cada `F.sum(F.when(...).otherwise(0))` convierte la condición en un 1 o un 0 por fila y los suma: es un **contador** con condición.
37. Las horas medias usan `F.when()` **sin** `otherwise()`: los tickets abiertos quedan como `NULL` y `avg()` los ignora. En Redes, solo cuentan los cerrados: (4 + 10) / 2 = 7,0.
38. En ERP la media es (18 + 6) / 2 = 12,0. En Correo solo hay un ticket cerrado, con 2 horas.
39. `pct_resueltas` se calcula con `withColumn()` **después** de agrupar, usando las columnas ya agregadas `total` y `abiertas`.
40. Con tres filtros y tres `groupBy()` se obtendría lo mismo, pero Spark tendría que recorrer los datos tres veces y después habría que unir los resultados. Con agregaciones condicionales basta **una pasada**.
---

### Ejemplo 3.2 : Ventas trimestrales de una cadena de ópticas

> Enunciado
Una cadena de ópticas quiere un cuadro con una fila por tienda y una columna por trimestre, como el que prepararía en una hoja de cálculo. La Óptica Playa abrió en el segundo trimestre y cerró por obras en el cuarto, y la Óptica Norte tiene dos registros en el primer trimestre. Después hay que rellenar los huecos con 0 y añadir el total anual.

```python
from pyspark.sql import functions as F

ventas = spark.createDataFrame(
    [("Óptica Centro", "T1", 12400.0), ("Óptica Centro", "T2", 15100.0),
     ("Óptica Centro", "T3", 9800.0), ("Óptica Centro", "T4", 16900.0),
     ("Óptica Playa", "T2", 8300.0), ("Óptica Playa", "T3", 21500.0),
     ("Óptica Norte", "T1", 7600.0), ("Óptica Norte", "T1", 1200.0),
     ("Óptica Norte", "T4", 9900.0)],
    "tienda STRING, trimestre STRING, importe DOUBLE",
)

tabla = (
    ventas
    .groupBy("tienda")
    .pivot("trimestre", ["T1", "T2", "T3", "T4"])
    .agg(F.sum("importe"))
    .orderBy("tienda")
)
tabla.show()

tabla.fillna(0).withColumn("anual", F.col("T1") + F.col("T2") + F.col("T3") + F.col("T4")).show()
```

**Salida esperada:**

```plain text
+-------------+-------+-------+-------+-------+
|       tienda|     T1|     T2|     T3|     T4|
+-------------+-------+-------+-------+-------+
|Óptica Centro|12400.0|15100.0| 9800.0|16900.0|
| Óptica Norte| 8800.0|   NULL|   NULL| 9900.0|
| Óptica Playa|   NULL| 8300.0|21500.0|   NULL|
+-------------+-------+-------+-------+-------+

+-------------+-------+-------+-------+-------+-------+
|       tienda|     T1|     T2|     T3|     T4|  anual|
+-------------+-------+-------+-------+-------+-------+
|Óptica Centro|12400.0|15100.0| 9800.0|16900.0|54200.0|
| Óptica Norte| 8800.0|    0.0|    0.0| 9900.0|18700.0|
| Óptica Playa|    0.0| 8300.0|21500.0|    0.0|29800.0|
+-------------+-------+-------+-------+-------+-------+
```

---

**Highlights:**

41. `pivot("trimestre", ["T1", "T2", "T3", "T4"])` crea **una columna por cada valor** de la lista, en ese orden.
42. Las dos filas de Óptica Norte en T1 se **suman** dentro de la misma celda: 7 600 + 1 200 = 8 800. `pivot()` siempre va seguido de una agregación.
43. Los trimestres sin ventas quedan como `NULL`. No significa «0 €», sino «no hay datos»: decidir si se rellenan con 0 es una decisión de negocio.
44. `fillna(0)` sustituye los nulos de todas las columnas numéricas. Sin él, `T1 + T2 + T3 + T4` daría `NULL` en las tiendas con algún hueco, porque cualquier operación con `NULL` da `NULL`.
45. Si no se pasa la lista de valores, Spark los busca recorriendo los datos y ordena las columnas alfabéticamente. Con la lista se evita esa pasada extra y se controla el orden.
---

## Sección 4. Funciones de fecha

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-015.png)

---

**Convertir texto en fecha**

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-016.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F

df.withColumn("fecha", F.to_date("texto"))                          # yyyy-MM-dd
df.withColumn("fecha", F.to_date("texto", "dd/MM/yyyy"))
df.withColumn("momento", F.to_timestamp("texto", "dd/MM/yyyy HH:mm"))

F.year("fecha"), F.month("fecha"), F.dayofweek("fecha"), F.hour("momento")
F.date_format("fecha", "yyyy-MM")
F.date_add("fecha", 30)
F.datediff("fecha_fin", "fecha_inicio")

df.groupBy(F.date_format("fecha", "yyyy-MM").alias("mes"))          # agrupar por una expresión
```

---

### Ejemplo 4.1 · Plazos de cobro de las facturas de una consultora

> Enunciado
Una consultora emite facturas con un plazo de pago de **30 días**. El departamento financiero quiere saber, para cada factura, el año y el mes de emisión, el periodo contable (`yyyy-MM`), la fecha de vencimiento, cuántos días tardó en cobrarse y si se pagó tarde. Una factura todavía no se ha cobrado.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

facturas = spark.createDataFrame(
    [("F-101", "2026-01-15", "2026-02-10", 3200.0),
     ("F-102", "2026-01-28", "2026-03-20", 1450.0),
     ("F-103", "2026-02-03", "2026-02-25", 980.0),
     ("F-104", "2026-02-17", None, 2750.0)],
    "factura STRING, emision STRING, pago STRING, importe DOUBLE",
)

con_fechas = (
    facturas
    .withColumn("emision", F.to_date("emision"))
    .withColumn("pago", F.to_date("pago"))
    .withColumn("anio", F.year("emision"))
    .withColumn("mes", F.month("emision"))
    .withColumn("periodo", F.date_format("emision", "yyyy-MM"))
    .withColumn("vencimiento", F.date_add("emision", 30))
    .withColumn("dias_cobro", F.datediff("pago", "emision"))
    .withColumn("pagada_tarde", col("pago") > col("vencimiento"))
)
con_fechas.printSchema()
con_fechas.drop("importe").show()
```

**Salida esperada:**

```plain text
root
 |-- factura: string (nullable = true)
 |-- emision: date (nullable = true)
 |-- pago: date (nullable = true)
 |-- importe: double (nullable = true)
 |-- anio: integer (nullable = true)
 |-- mes: integer (nullable = true)
 |-- periodo: string (nullable = true)
 |-- vencimiento: date (nullable = true)
 |-- dias_cobro: integer (nullable = true)
 |-- pagada_tarde: boolean (nullable = true)

+-------+----------+----------+----+---+-------+-----------+----------+------------+
|factura|   emision|      pago|anio|mes|periodo|vencimiento|dias_cobro|pagada_tarde|
+-------+----------+----------+----+---+-------+-----------+----------+------------+
|  F-101|2026-01-15|2026-02-10|2026|  1|2026-01| 2026-02-14|        26|       false|
|  F-102|2026-01-28|2026-03-20|2026|  1|2026-01| 2026-02-27|        51|        true|
|  F-103|2026-02-03|2026-02-25|2026|  2|2026-02| 2026-03-05|        22|       false|
|  F-104|2026-02-17|      NULL|2026|  2|2026-02| 2026-03-19|      NULL|        NULL|
+-------+----------+----------+----+---+-------+-----------+----------+------------+
```

---

**Highlights:**

46. `F.to_date("emision")` convierte el texto en `DATE` porque tiene el formato estándar `yyyy-MM-dd`. El esquema lo confirma: `emision` y `pago` son `date`.
47. `year()` y `month()` devuelven **enteros**; `date_format()` devuelve un **texto**. Para agrupar por mes conviene el texto `"2026-01"`: incluye el año y se ordena bien.
48. `date_add()` resuelve el cambio de mes: 28 de enero + 30 días = 27 de febrero.
49. `datediff("pago", "emision")` va **en ese orden**: fecha final primero. Al revés daría días negativos.
50. F-102 se cobró el 20 de marzo, después de su vencimiento: `pagada_tarde = true`.
51. F-104 no tiene fecha de pago: `datediff()` y la comparación dan `NULL`. No es «pagada a tiempo», es «todavía no se sabe».
52. Se usa `drop("importe")` solo para que la tabla quepa en pantalla.
---

### Ejemplo 4.2 · Reservas de un restaurante por mes y turno

> Enunciado
Un grupo de restauración exporta las reservas con la fecha y la hora en formato europeo: `dd/MM/yyyy HH:mm`. Quiere clasificar cada reserva en **comida** (antes de las 17:00) o **cena**, saber si cae en **fin de semana** y, por mes y turno, el número de reservas, de comensales y el gasto medio por comensal.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

reservas = spark.createDataFrame(
    [("R-1", "03/10/2026 18:45", 2, 64.0), ("R-2", "11/10/2026 21:10", 4, 152.0),
     ("R-3", "17/10/2026 14:30", 2, 58.0), ("R-4", "02/11/2026 20:00", 6, 231.0),
     ("R-5", "14/11/2026 13:15", 3, 96.0), ("R-6", "15/11/2026 22:05", 2, 71.0),
     ("R-7", "28/11/2026 21:30", 5, 188.0)],
    "reserva STRING, fecha_hora STRING, comensales INT, importe DOUBLE",
)

limpias = (
    reservas
    .withColumn("fecha_hora", F.to_timestamp("fecha_hora", "dd/MM/yyyy HH:mm"))
    .withColumn("fecha", F.to_date("fecha_hora"))
    .withColumn("hora", F.hour("fecha_hora"))
    .withColumn("turno", F.when(col("hora") < 17, "comida").otherwise("cena"))
    .withColumn("dia_semana", F.dayofweek("fecha"))
    .withColumn("fin_de_semana", col("dia_semana").isin(1, 7))
)
limpias.select("reserva", "fecha_hora", "fecha", "hora", "turno", "dia_semana", "fin_de_semana").show()

(limpias
 .groupBy(F.date_format("fecha", "yyyy-MM").alias("mes"), "turno")
 .agg(F.count("*").alias("reservas"),
      F.sum("comensales").alias("comensales"),
      F.round(F.sum("importe") / F.sum("comensales"), 2).alias("gasto_por_comensal"))
 .orderBy("mes", "turno")
 .show())
```

**Salida esperada:**

```plain text
+-------+-------------------+----------+----+------+----------+-------------+
|reserva|         fecha_hora|     fecha|hora| turno|dia_semana|fin_de_semana|
+-------+-------------------+----------+----+------+----------+-------------+
|    R-1|2026-10-03 18:45:00|2026-10-03|  18|  cena|         7|         true|
|    R-2|2026-10-11 21:10:00|2026-10-11|  21|  cena|         1|         true|
|    R-3|2026-10-17 14:30:00|2026-10-17|  14|comida|         7|         true|
|    R-4|2026-11-02 20:00:00|2026-11-02|  20|  cena|         2|        false|
|    R-5|2026-11-14 13:15:00|2026-11-14|  13|comida|         7|         true|
|    R-6|2026-11-15 22:05:00|2026-11-15|  22|  cena|         1|         true|
|    R-7|2026-11-28 21:30:00|2026-11-28|  21|  cena|         7|         true|
+-------+-------------------+----------+----+------+----------+-------------+

+-------+------+--------+----------+------------------+
|    mes| turno|reservas|comensales|gasto_por_comensal|
+-------+------+--------+----------+------------------+
|2026-10|  cena|       2|         6|              36.0|
|2026-10|comida|       1|         2|              29.0|
|2026-11|  cena|       3|        13|             37.69|
|2026-11|comida|       1|         3|              32.0|
+-------+------+--------+----------+------------------+
```

---

**Highlights:**

53. `to_timestamp()` necesita el formato exacto del texto: `"dd/MM/yyyy HH:mm"`. Con otro formato, el resultado sería `NULL` o un error.
54. `to_date()` aplicado a un `TIMESTAMP` se queda solo con la fecha, sin la hora.
55. `dayofweek()` empieza la semana en **domingo** (1) y la termina en **sábado** (7). Por eso el fin de semana es `isin(1, 7)`. El 2 de noviembre de 2026 es lunes (2).
56. `groupBy()` admite **expresiones** además de nombres de columna: `F.date_format("fecha", "yyyy-MM").alias("mes")` crea la columna de agrupación al vuelo.
57. El gasto por comensal se calcula como `sum(importe) / sum(comensales)`, **no** como la media de los gastos por reserva. En las cenas de noviembre: (231 + 71 + 188) / (6 + 2 + 5) = 490 / 13 = 37,69 €.
58. Los textos de fecha y hora no llevan zona horaria, así que el resultado es el mismo en los tres entornos aunque la zona horaria de la sesión sea distinta (en Databricks suele ser UTC; en local y Docker, la del equipo o del contenedor).
---

## Sección 5. Joins

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-017.png)

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-018.png)

**Cómo se escribe la condición**

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-019.png)

---

**Broadcast join**

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-020.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

df1.join(df2, on="clave", how="inner")
df1.join(df2, on=["clave1", "clave2"], how="left")
df1.join(df2, df1.id == df2.id_externo, "inner")
df1.join(df2, on="clave", how="left_anti")             # filas de df1 sin pareja en df2

a = df.alias("a")
b = otro.alias("b")
a.join(b, col("a.x") == col("b.y")).select(col("a.x"), col("b.z").alias("z_de_b"))

df_grande.join(F.broadcast(df_pequeno), on="clave")
```

---

### Ejemplo 5.1 · Enriquecer los pedidos de una tienda de muebles con los datos del cliente

> Enunciado
Una tienda de muebles para empresas guarda los pedidos con el código del cliente, pero el informe comercial necesita su nombre y su ciudad, que están en otra tabla. Se unen por `id_cliente`.

```python
from pyspark.sql.functions import col

clientes = spark.createDataFrame(
    [("C-1", "Interiores Sol", "Valencia"), ("C-2", "Hotel Brisa", "Alicante"),
     ("C-3", "Oficinas Meridiano", "Madrid")],
    "id_cliente STRING, cliente STRING, ciudad STRING",
)
pedidos = spark.createDataFrame(
    [("PD-10", "C-1", "Sofá 3 plazas", 890.0), ("PD-11", "C-2", "Mesa de comedor", 640.0),
     ("PD-12", "C-1", "Lámpara de pie", 120.0), ("PD-13", "C-2", "Silla tapizada", 85.0)],
    "pedido STRING, id_cliente STRING, producto STRING, importe DOUBLE",
)

enriquecidos = pedidos.join(clientes, on="id_cliente", how="inner")
enriquecidos.printSchema()
enriquecidos.select("pedido", "cliente", "ciudad", "producto", "importe").orderBy("pedido").show()
```

**Salida esperada:**

```plain text
root
 |-- id_cliente: string (nullable = true)
 |-- pedido: string (nullable = true)
 |-- producto: string (nullable = true)
 |-- importe: double (nullable = true)
 |-- cliente: string (nullable = true)
 |-- ciudad: string (nullable = true)

+------+--------------+--------+---------------+-------+
|pedido|       cliente|  ciudad|       producto|importe|
+------+--------------+--------+---------------+-------+
| PD-10|Interiores Sol|Valencia|  Sofá 3 plazas|  890.0|
| PD-11|   Hotel Brisa|Alicante|Mesa de comedor|  640.0|
| PD-12|Interiores Sol|Valencia| Lámpara de pie|  120.0|
| PD-13|   Hotel Brisa|Alicante| Silla tapizada|   85.0|
+------+--------------+--------+---------------+-------+
```

---

**Highlights:**

59. Con `on="id_cliente"`, la clave aparece **una sola vez** en el resultado, y es la **primera** columna.
60. Después vienen las columnas del DataFrame de la izquierda (`pedidos`) y luego las de la derecha (`clientes`).
61. Interiores Sol tiene dos pedidos, así que sus datos aparecen **dos veces**: un join repite las columnas de un lado tantas veces como parejas encuentre en el otro.
62. Oficinas Meridiano no tiene pedidos y, como el join es `inner`, no aparece.
63. Esta operación (añadir a cada hecho los datos descriptivos de otra tabla) se llama **enriquecer** y es el uso más habitual de los joins.
---

### Ejemplo 5.2 · Los cuatro joins clásicos: catálogo y ventas

> Enunciado
Una tienda de pequeño electrodoméstico compara su catálogo con las ventas del día. Hay un producto del catálogo sin ventas (la tostadora, `A2`) y una venta de un producto que no está en el catálogo (`Z9`). Se ejecutan los cuatro tipos de join en un bucle para ver qué devuelve cada uno.

```python
from pyspark.sql.functions import col

catalogo = spark.createDataFrame(
    [("A1", "Cafetera"), ("A2", "Tostadora"), ("A3", "Batidora")],
    "sku STRING, producto STRING",
)
ventas = spark.createDataFrame(
    [("A1", 5), ("A1", 2), ("A3", 1), ("Z9", 4)],
    "sku STRING, unidades INT",
)

for tipo in ["inner", "left", "right", "full"]:
    resultado = catalogo.join(ventas, on="sku", how=tipo).orderBy("sku", "unidades")
    print(f"---{tipo}:{resultado.count()} filas ---")
    resultado.show()
```

**Salida esperada:**

```plain text
--- inner: 3 filas ---
+---+--------+--------+
|sku|producto|unidades|
+---+--------+--------+
| A1|Cafetera|       2|
| A1|Cafetera|       5|
| A3|Batidora|       1|
+---+--------+--------+

--- left: 4 filas ---
+---+---------+--------+
|sku| producto|unidades|
+---+---------+--------+
| A1| Cafetera|       2|
| A1| Cafetera|       5|
| A2|Tostadora|    NULL|
| A3| Batidora|       1|
+---+---------+--------+

--- right: 4 filas ---
+---+--------+--------+
|sku|producto|unidades|
+---+--------+--------+
| A1|Cafetera|       2|
| A1|Cafetera|       5|
| A3|Batidora|       1|
| Z9|    NULL|       4|
+---+--------+--------+

--- full: 5 filas ---
+---+---------+--------+
|sku| producto|unidades|
+---+---------+--------+
| A1| Cafetera|       2|
| A1| Cafetera|       5|
| A2|Tostadora|    NULL|
| A3| Batidora|       1|
| Z9|     NULL|       4|
+---+---------+--------+
```

---

**Highlights:**

64. **inner**: solo los SKU que están en los dos lados. La tostadora y `Z9` desaparecen.
65. **left**: todo el catálogo. La tostadora aparece con `unidades = NULL`: «está en el catálogo, pero no se ha vendido».
66. **right**: todas las ventas. `Z9` aparece con `producto = NULL`: «se ha vendido algo que no está en el catálogo», un error de datos que habrá que investigar.
67. **full**: todo, de los dos lados: 3 filas con pareja + 1 solo del catálogo + 1 solo de ventas = 5.
68. La cafetera aparece **dos veces** en todos los joins porque tiene dos ventas.
69. El tipo de join se pasa como un **texto**, así que se puede guardar en una variable y recorrer con un bucle de Python.
---

### Ejemplo 5.3 · Clientes sin facturas y facturas huérfanas

> Enunciado
Una gestoría que lleva la contabilidad de pequeños negocios quiere saber qué clientes han tenido actividad este mes (tienen alguna factura), cuáles no (para llamarlos) y si hay **facturas que apuntan a un cliente que no existe**, lo que indicaría un error en la carga de datos.

```python
from pyspark.sql.functions import col

clientes = spark.createDataFrame(
    [("C-1", "Gimnasio Atlas"), ("C-2", "Clínica Delta"), ("C-3", "Bar La Ribera"),
     ("C-4", "Taller Moreno")],
    "id_cliente STRING, cliente STRING",
)
facturas = spark.createDataFrame(
    [("F-1", "C-1", 300.0), ("F-2", "C-1", 120.0), ("F-3", "C-3", 75.0), ("F-4", "C-9", 410.0)],
    "factura STRING, id_cliente STRING, importe DOUBLE",
)

print("1) Clientes que tienen alguna factura (left_semi)")
clientes.join(facturas, on="id_cliente", how="left_semi").orderBy("id_cliente").show()

print("2) Clientes sin facturas (left_anti)")
clientes.join(facturas, on="id_cliente", how="left_anti").orderBy("id_cliente").show()

print("3) Facturas de clientes que no existen (control de integridad)")
huerfanas = facturas.join(clientes, on="id_cliente", how="left_anti")
huerfanas.show()
print("Facturas huérfanas:", huerfanas.count())
```

**Salida esperada:**

```plain text
1) Clientes que tienen alguna factura (left_semi)
+----------+--------------+
|id_cliente|       cliente|
+----------+--------------+
|       C-1|Gimnasio Atlas|
|       C-3| Bar La Ribera|
+----------+--------------+

2) Clientes sin facturas (left_anti)
+----------+-------------+
|id_cliente|      cliente|
+----------+-------------+
|       C-2|Clínica Delta|
|       C-4|Taller Moreno|
+----------+-------------+

3) Facturas de clientes que no existen (control de integridad)
+----------+-------+-------+
|id_cliente|factura|importe|
+----------+-------+-------+
|       C-9|    F-4|  410.0|
+----------+-------+-------+

Facturas huérfanas: 1
```

---

**Highlights:**

70. `left_semi` devuelve los clientes que **tienen pareja**, pero **solo con sus columnas**: no añade las de las facturas.
71. Gimnasio Atlas tiene dos facturas, pero aparece **una sola vez**. Un `inner` lo habría duplicado. `left_semi` responde a la pregunta «¿tiene alguna?», no «¿cuáles?».
72. `left_anti` devuelve los que **no tienen pareja**: Clínica Delta y Taller Moreno no tienen facturas.
73. En el paso 3 el orden de los DataFrames se invierte: ahora la izquierda son las facturas. `F-4` apunta al cliente `C-9`, que no existe: es una **factura huérfana**.
74. En la salida del paso 3, `id_cliente` aparece primero porque es la clave del join, aunque en `facturas` era la segunda columna.
75. Este control (`hechos.join(dimension, on=clave, how="left_anti")`) se coloca en los pipelines antes de cargar los datos: si devuelve filas, algo no cuadra.
---

### Ejemplo 5.4 - Claves con distinto nombre y la misma tabla dos veces

> Enunciado
Una empresa de logística registra los traslados de palets entre sus almacenes. Cada traslado tiene un almacén de **origen** y uno de **destino**, y los dos son códigos de la **misma** tabla de almacenes. El informe tiene que mostrar el nombre de la ciudad de origen y el de la ciudad de destino.

```python
from pyspark.sql.functions import col

almacenes = spark.createDataFrame(
    [("MAD", "Madrid", "Getafe"), ("BCN", "Barcelona", "El Prat"), ("VLC", "Valencia", "Riba-roja")],
    "codigo STRING, ciudad STRING, poligono STRING",
)
traslados = spark.createDataFrame(
    [("TR-1", "MAD", "BCN", 22), ("TR-2", "BCN", "VLC", 8), ("TR-3", "VLC", "MAD", 15)],
    "traslado STRING, origen STRING, destino STRING, palets INT",
)

t = traslados.alias("t")
o = almacenes.alias("o")
d = almacenes.alias("d")

informe = (
    t.join(o, col("t.origen") == col("o.codigo"), "inner")
     .join(d, col("t.destino") == col("d.codigo"), "inner")
     .select(
         col("t.traslado"),
         col("o.ciudad").alias("ciudad_origen"),
         col("d.ciudad").alias("ciudad_destino"),
         col("t.palets"),
     )
     .orderBy("traslado")
)
informe.show()
```

**Salida esperada:**

```plain text
+--------+-------------+--------------+------+
|traslado|ciudad_origen|ciudad_destino|palets|
+--------+-------------+--------------+------+
|    TR-1|       Madrid|     Barcelona|    22|
|    TR-2|    Barcelona|      Valencia|     8|
|    TR-3|     Valencia|        Madrid|    15|
+--------+-------------+--------------+------+
```

---

**Highlights:**

76. Las claves no se llaman igual (`origen` frente a `codigo`), así que la condición se escribe como una **comparación** entre columnas: `col("t.origen") == col("o.codigo")`.
77. La tabla `almacenes` se usa **dos veces**, con dos papeles distintos. Cada uso recibe su propio alias: `o` para el origen y `d` para el destino.
78. Sin alias, después del segundo join habría **dos** columnas `ciudad` y Spark no sabría a cuál se refiere `col("ciudad")`. Con alias, `col("o.ciudad")` y `col("d.ciudad")` no son ambiguas.
79. En el `select()` final se renombran con `alias()` para que el resultado tenga nombres claros. El alias de la **tabla** (`o`, `d`) solo sirve dentro de la consulta.
80. Los joins se **encadenan**: el resultado del primero se une con la tercera tabla.
81. Con alias y `col("alias.columna")` el código funciona igual en PySpark clásico y en Spark Connect. La otra forma, `traslados.origen == almacenes.codigo`, da problemas cuando el mismo DataFrame aparece dos veces: es preferible acostumbrarse a los alias.
---

### Ejemplo 5.5 - Join con una tabla pequeña y agregación posterior

> Enunciado
Un supermercado online calcula la facturación con IVA de cada categoría. Las líneas de venta solo tienen el código de categoría; el nombre y el tipo de IVA están en una tabla de **tres filas**. Como esa tabla es diminuta, se pide un **broadcast join**.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

categorias = spark.createDataFrame(
    [("ELEC", "Electrónica", 0.21), ("ALIM", "Alimentación", 0.10), ("LIBR", "Libros", 0.04)],
    "cod_categoria STRING, categoria STRING, iva DOUBLE",
)
lineas = spark.createDataFrame(
    [("L1", "ELEC", 2, 199.0), ("L2", "ALIM", 10, 3.2), ("L3", "LIBR", 3, 18.5),
     ("L4", "ELEC", 1, 649.0), ("L5", "ALIM", 25, 1.9), ("L6", "LIBR", 1, 32.0)],
    "linea STRING, cod_categoria STRING, unidades INT, precio DOUBLE",
)

por_categoria = (
    lineas
    .join(F.broadcast(categorias), on="cod_categoria", how="inner")
    .withColumn("base", col("unidades") * col("precio"))
    .withColumn("total", col("base") * (1 + col("iva")))
    .groupBy("categoria")
    .agg(F.count("*").alias("lineas"),
         F.round(F.sum("base"), 2).alias("base"),
         F.round(F.sum("total"), 2).alias("total_con_iva"))
    .orderBy(col("total_con_iva").desc())
)
por_categoria.show()
```

**Salida esperada:**

```plain text
+------------+------+------+-------------+
|   categoria|lineas|  base|total_con_iva|
+------------+------+------+-------------+
| Electrónica|     2|1047.0|      1266.87|
|      Libros|     2|  87.5|         91.0|
|Alimentación|     2|  79.5|        87.45|
+------------+------+------+-------------+
```

---

**Highlights:**

82. `F.broadcast(categorias)` indica a Spark que envíe una copia de la tabla pequeña a cada executor. Así las líneas de venta, que en un caso real serían millones, no tienen que moverse entre particiones para hacer el join.
83. El resultado es el mismo con o sin `broadcast()`: solo cambia **cómo** se ejecuta. Con `por_categoria.explain()` (Clase 26, Ejemplo 5.3) se ve en el plan: en local y en Docker aparece un nodo `BroadcastHashJoin`; en Databricks, un nodo de Photon cuyo nombre contiene `Broadcast`.
84. Después del join, cada línea tiene su tipo de IVA y se puede calcular el total. El patrón **join → columnas calculadas → groupBy** es el más habitual para construir informes.
85. Electrónica: (2 × 199 + 649) × 1,21 = 1 047 × 1,21 = 1 266,87 €. Alimentación lleva IVA del 10 % y Libros del 4 %.
86. Los redondeos se hacen **al final**, sobre las sumas. Redondear cada línea antes de sumar puede acumular errores de céntimos.
---

## Sección 6. Funciones de ventana

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-021.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-022.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col
from pyspark.sql.window import Window

w = Window.partitionBy("clave").orderBy(col("fecha").desc())
df.withColumn("n", F.row_number().over(w)).filter(col("n") == 1)     # deduplicar

w_rank = Window.partitionBy("grupo").orderBy(col("valor").desc())
df.withColumn("puesto", F.dense_rank().over(w_rank))

w_tiempo = Window.partitionBy("grupo").orderBy("fecha")
df.withColumn("anterior", F.lag("valor", 1).over(w_tiempo))
df.withColumn("acumulado", F.sum("valor").over(
    w_tiempo.rowsBetween(Window.unboundedPreceding, Window.currentRow)))
df.withColumn("media_movil", F.avg("valor").over(w_tiempo.rowsBetween(-2, 0)))
```

---

### Ejemplo 6.1 · Quedarse con la versión más reciente de cada cliente

>
El CRM de una distribuidora envía **todas** las modificaciones de los datos de sus clientes: cada vez que un cliente cambia de email o de ciudad llega una fila nueva. Para cargar la tabla de clientes hay que quedarse solo con la **versión vigente**, la de la fecha más reciente.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col
from pyspark.sql.window import Window

cambios = spark.createDataFrame(
    [("CL-7", "2026-09-02", "ana.gil@correo.es", "Zaragoza"),
     ("CL-7", "2026-10-15", "ana.gil@empresa.es", "Zaragoza"),
     ("CL-8", "2026-08-20", "pablo@tienda.es", "Lleida"),
     ("CL-7", "2026-11-03", "ana.gil@empresa.es", "Huesca"),
     ("CL-9", "2026-10-01", "marta@estudio.es", "Soria"),
     ("CL-8", "2026-11-10", "pablo.rey@tienda.es", "Lleida")],
    "id_cliente STRING, actualizado STRING, email STRING, ciudad STRING",
).withColumn("actualizado", F.to_date("actualizado"))

por_cliente = Window.partitionBy("id_cliente").orderBy(col("actualizado").desc())

numeradas = cambios.withColumn("version", F.row_number().over(por_cliente))
numeradas.orderBy("id_cliente", "version").show()

vigentes = numeradas.filter(col("version") == 1).drop("version").orderBy("id_cliente")
vigentes.show()
print("Registros:", cambios.count(), "| clientes:", vigentes.count())
```

**Salida esperada:**

```plain text
+----------+-----------+-------------------+--------+-------+
|id_cliente|actualizado|              email|  ciudad|version|
+----------+-----------+-------------------+--------+-------+
|      CL-7| 2026-11-03| ana.gil@empresa.es|  Huesca|      1|
|      CL-7| 2026-10-15| ana.gil@empresa.es|Zaragoza|      2|
|      CL-7| 2026-09-02|  ana.gil@correo.es|Zaragoza|      3|
|      CL-8| 2026-11-10|pablo.rey@tienda.es|  Lleida|      1|
|      CL-8| 2026-08-20|    pablo@tienda.es|  Lleida|      2|
|      CL-9| 2026-10-01|   marta@estudio.es|   Soria|      1|
+----------+-----------+-------------------+--------+-------+

+----------+-----------+-------------------+------+
|id_cliente|actualizado|              email|ciudad|
+----------+-----------+-------------------+------+
|      CL-7| 2026-11-03| ana.gil@empresa.es|Huesca|
|      CL-8| 2026-11-10|pablo.rey@tienda.es|Lleida|
|      CL-9| 2026-10-01|   marta@estudio.es| Soria|
+----------+-----------+-------------------+------+

Registros: 6 | clientes: 3
```

---

**Highlights:**

87. `partitionBy("id_cliente")` reinicia la numeración para cada cliente. `orderBy(col("actualizado").desc())` pone la más reciente primero.
88. `row_number()` numera 1, 2, 3… dentro de cada cliente. La versión 1 es siempre la vigente.
89. A diferencia de `groupBy()`, la ventana **conserva todas las filas** y añade la columna `version`. Por eso en el primer `show()` siguen estando las 6.
90. Con `groupBy("id_cliente").agg(F.max("actualizado"))` se obtendría la fecha más reciente, pero **no** el email y la ciudad de esa fila. Con la ventana se conserva la fila completa.
91. `dropDuplicates(["id_cliente"])` (Clase 26, Ejemplo 7.3) también deja una fila por cliente, pero **no se puede elegir cuál**. Con `row_number()` se decide de forma explícita y reproducible.
92. Se usa `row_number()` y no `rank()` porque se necesita exactamente **una** fila por cliente aunque haya dos cambios con la misma fecha.
93. `partitionBy()` de una ventana **no** tiene nada que ver con las particiones de Spark (Clase 26, Sección 2): significa «grupo de filas sobre el que se calcula». Eso sí, para calcular la ventana Spark reúne cada grupo en una misma partición, así que provoca un **shuffle**, igual que `groupBy()`.
---

### Ejemplo 6.2 · Ranking de productos por categoría con empates

> Enunciado
Una tienda de deporte quiere el ranking de productos más vendidos dentro de cada categoría. Hay empates: la bota de montaña y la sandalia de trekking han vendido lo mismo, y también la chaqueta y las mallas. Se comparan las tres funciones de ranking y se obtiene el **top 2** de cada categoría sin dejar fuera a los empatados.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col
from pyspark.sql.window import Window

ventas = spark.createDataFrame(
    [("Calzado", "Zapatilla running", 540), ("Calzado", "Bota montaña", 410),
     ("Calzado", "Sandalia trekking", 410), ("Calzado", "Zapatilla trail", 230),
     ("Textil", "Chaqueta cortavientos", 300), ("Textil", "Camiseta técnica", 720),
     ("Textil", "Mallas", 300)],
    "categoria STRING, producto STRING, unidades INT",
)

ventana = Window.partitionBy("categoria").orderBy(col("unidades").desc())
con_desempate = Window.partitionBy("categoria").orderBy(col("unidades").desc(), col("producto"))

ranking = (
    ventas
    .withColumn("row_number", F.row_number().over(con_desempate))
    .withColumn("rank", F.rank().over(ventana))
    .withColumn("dense_rank", F.dense_rank().over(ventana))
    .orderBy("categoria", "row_number", "producto")
)
ranking.show(truncate=False)

print("Top 2 por categoría (con empates):")
(ranking
 .filter(col("dense_rank") <= 2)
 .select("categoria", "producto", "unidades")
 .orderBy("categoria", col("unidades").desc(), "producto")
 .show(truncate=False))
```

**Salida esperada:**

```plain text
+---------+---------------------+--------+----------+----+----------+
|categoria|producto             |unidades|row_number|rank|dense_rank|
+---------+---------------------+--------+----------+----+----------+
|Calzado  |Zapatilla running    |540     |1         |1   |1         |
|Calzado  |Bota montaña         |410     |2         |2   |2         |
|Calzado  |Sandalia trekking    |410     |3         |2   |2         |
|Calzado  |Zapatilla trail      |230     |4         |4   |3         |
|Textil   |Camiseta técnica     |720     |1         |1   |1         |
|Textil   |Chaqueta cortavientos|300     |2         |2   |2         |
|Textil   |Mallas               |300     |3         |2   |2         |
+---------+---------------------+--------+----------+----+----------+

Top 2 por categoría (con empates):
+---------+---------------------+--------+
|categoria|producto             |unidades|
+---------+---------------------+--------+
|Calzado  |Zapatilla running    |540     |
|Calzado  |Bota montaña         |410     |
|Calzado  |Sandalia trekking    |410     |
|Textil   |Camiseta técnica     |720     |
|Textil   |Chaqueta cortavientos|300     |
|Textil   |Mallas               |300     |
+---------+---------------------+--------+
```

---

**Highlights:**

94. `rank()` y `dense_rank()` usan la misma ventana, `ventana`, que ordena solo por unidades: así pueden detectar los empates.
95. **`row_number()`** no admite empates: la bota y la sandalia reciben 2 y 3, aunque hayan vendido lo mismo. Si la ventana solo ordenara por unidades, cuál de las dos recibe el 2 **no estaría garantizado** y podría cambiar entre ejecuciones o entre entornos. Por eso usa otra ventana, `con_desempate`, que añade el nombre del producto como segundo criterio: la bota (B) va antes que la sandalia (S).
96. **`rank()`** les da el mismo puesto (2) y **salta** el 3: la zapatilla trail queda en el puesto 4. Es el criterio de una clasificación deportiva.
97. **`dense_rank()`** también les da el 2, pero **no salta**: la zapatilla trail queda en el 3.
98. Para un «top 2 con empates» se usa `dense_rank() <= 2`: entran el primero y **todos** los empatados en el segundo puesto. Con `row_number() <= 2` se perdería uno de los empatados al azar.
99. En el primer `show()` se añade `"producto"` al `orderBy()` por el mismo motivo: que el orden de las filas empatadas sea siempre el mismo.
100. La consulta encadenada se escribe entre paréntesis para repartirla en varias líneas sin usar `\`.
---

### Ejemplo 6.3 · Variación diaria, acumulado y media móvil de unas panaderías

> Enunciado
Una cadena de panaderías analiza las ventas diarias de dos locales. Para cada día quiere: las ventas del día anterior, la variación respecto a ese día, las ventas acumuladas desde el inicio de la semana y la media de los últimos 3 días.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col
from pyspark.sql.window import Window

diarias = spark.createDataFrame(
    [("Panadería Sol", "2026-11-02", 410.0), ("Panadería Sol", "2026-11-03", 385.0),
     ("Panadería Sol", "2026-11-04", 462.0), ("Panadería Sol", "2026-11-05", 520.0),
     ("Panadería Luna", "2026-11-02", 298.0), ("Panadería Luna", "2026-11-03", 341.0),
     ("Panadería Luna", "2026-11-04", 317.0)],
    "tienda STRING, fecha STRING, ventas DOUBLE",
).withColumn("fecha", F.to_date("fecha"))

por_tienda = Window.partitionBy("tienda").orderBy("fecha")
acumulado = por_tienda.rowsBetween(Window.unboundedPreceding, Window.currentRow)
ultimos_3 = por_tienda.rowsBetween(-2, Window.currentRow)

analisis = (
    diarias
    .withColumn("dia_anterior", F.lag("ventas", 1).over(por_tienda))
    .withColumn("variacion", F.round(col("ventas") - col("dia_anterior"), 2))
    .withColumn("acumulado", F.sum("ventas").over(acumulado))
    .withColumn("media_3_dias", F.round(F.avg("ventas").over(ultimos_3), 2))
    .orderBy("tienda", "fecha")
)
analisis.show()
```

**Salida esperada:**

```plain text
+--------------+----------+------+------------+---------+---------+------------+
|        tienda|     fecha|ventas|dia_anterior|variacion|acumulado|media_3_dias|
+--------------+----------+------+------------+---------+---------+------------+
|Panadería Luna|2026-11-02| 298.0|        NULL|     NULL|    298.0|       298.0|
|Panadería Luna|2026-11-03| 341.0|       298.0|     43.0|    639.0|       319.5|
|Panadería Luna|2026-11-04| 317.0|       341.0|    -24.0|    956.0|      318.67|
| Panadería Sol|2026-11-02| 410.0|        NULL|     NULL|    410.0|       410.0|
| Panadería Sol|2026-11-03| 385.0|       410.0|    -25.0|    795.0|       397.5|
| Panadería Sol|2026-11-04| 462.0|       385.0|     77.0|   1257.0|       419.0|
| Panadería Sol|2026-11-05| 520.0|       462.0|     58.0|   1777.0|      455.67|
+--------------+----------+------+------------+---------+---------+------------+
```

---

**Highlights:**

101. Las tres ventanas parten de la misma base, `por_tienda`, y se le añaden **marcos** distintos con `rowsBetween()`.
102. `lag("ventas", 1)` toma el valor de la fila anterior **de la misma tienda**. El primer día de cada tienda no tiene anterior y devuelve `NULL`, y por eso la variación también es `NULL`.
103. El acumulado usa el marco desde `unboundedPreceding` (la primera fila del grupo) hasta `currentRow`: en Panadería Sol, 410 → 410 + 385 = 795 → 795 + 462 = 1 257…
104. La media móvil usa el marco `(-2, currentRow)`: la fila actual y las dos anteriores. Los dos primeros días tienen menos de 3 filas disponibles, así que la media se calcula con las que hay.
105. El acumulado vuelve a empezar en cada tienda gracias a `partitionBy("tienda")`.
106. Para que `lag()` y los acumulados tengan sentido, la ventana **debe** estar ordenada por fecha. El `orderBy()` final solo sirve para mostrar las filas; no afecta a los cálculos.
---

## Sección 7. Spark SQL

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-023.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-024.png)

---

### Sintaxis

```python
df.createOrReplaceTempView("ventas")

resultado = spark.sql("""
    SELECT region, SUM(importe) AS total
    FROM ventas
    GROUP BY region
""")

resultado.filter(...)                                  # se sigue con la API de DataFrames

df.selectExpr("producto", "precio * 1.21 AS precio_con_iva")
df.withColumn("con_iva", F.expr("round(precio * 1.21, 2)"))
```

---

### Ejemplo 7.1 · Ingresos por plan de una plataforma de streaming

> Enunciado
Una plataforma de vídeo bajo demanda quiere los ingresos mensuales por plan en España, solo de los planes que generan al menos 10 € al mes. El analista lo escribe en SQL y después sigue con la API de DataFrames para calcular el ingreso anual y comprobar si cada plan supera el objetivo de 300 €.

```python
from pyspark.sql import functions as F

suscripciones = spark.createDataFrame(
    [("U-1", "Premium", "España", 14.99), ("U-2", "Básico", "España", 7.99),
     ("U-3", "Premium", "México", 9.99), ("U-4", "Familiar", "España", 19.99),
     ("U-5", "Básico", "México", 4.99), ("U-6", "Premium", "España", 14.99),
     ("U-7", "Familiar", "México", 12.99), ("U-8", "Premium", "México", 9.99)],
    "usuario STRING, plan STRING, pais STRING, cuota DOUBLE",
)
suscripciones.createOrReplaceTempView("suscripciones")

por_plan = spark.sql("""
    SELECT plan,
           COUNT(*)              AS usuarios,
           ROUND(SUM(cuota), 2)  AS ingresos_mes
    FROM suscripciones
    WHERE pais = 'España'
    GROUP BY plan
    HAVING SUM(cuota) >= 10
    ORDER BY ingresos_mes DESC
""")
print("Tipo del resultado:", type(por_plan).__name__)
por_plan.show()

(por_plan
 .withColumn("ingresos_anio", F.round(F.col("ingresos_mes") * 12, 2))
 .selectExpr("plan", "ingresos_anio", "ingresos_anio > 300 AS objetivo_cumplido")
 .show())
```

**Salida esperada:**

```plain text
Tipo del resultado: DataFrame
+--------+--------+------------+
|    plan|usuarios|ingresos_mes|
+--------+--------+------------+
| Premium|       2|       29.98|
|Familiar|       1|       19.99|
+--------+--------+------------+

+--------+-------------+-----------------+
|    plan|ingresos_anio|objetivo_cumplido|
+--------+-------------+-----------------+
| Premium|       359.76|             true|
|Familiar|       239.88|            false|
+--------+-------------+-----------------+
```

---

**Highlights:**

107. `createOrReplaceTempView("suscripciones")` permite usar el DataFrame como si fuera una tabla dentro del SQL. «OrReplace» hace que la celda se pueda volver a ejecutar sin error.
108. `spark.sql()` devuelve un **DataFrame** normal: se le puede aplicar `withColumn()`, `filter()`, `show()`… `type(por_plan).__name__` es `DataFrame` en los tres entornos, aunque en Databricks sea la clase `DataFrame` de Spark Connect.
109. El `WHERE` deja solo los usuarios de España y el `HAVING` descarta el plan Básico, que solo suma 7,99 €. Es la misma lógica de filtrar antes y después de agrupar del Ejemplo 2.2.
110. Las comillas triples `"""` permiten escribir la consulta en varias líneas, con sangría, como en un editor de SQL.
111. `selectExpr()` recibe expresiones **en SQL** como textos: `"ingresos_anio > 300 AS objetivo_cumplido"` crea una columna booleana.
112. Mezclar SQL y la API no tiene coste: Spark construye un único plan con todo y lo optimiza a la vez.
---

### Ejemplo 7.2 · Saldo de las cuentas con una CTE y una función de ventana

> Enunciado
Un banco recibe los movimientos de sus cuentas con la fecha como texto. Necesita el **saldo acumulado** después de cada movimiento y marcar los momentos en que una cuenta queda **en descubierto** (saldo negativo). El equipo, que viene de SQL Server, lo resuelve con CTE y una función de ventana.

```python
movimientos = spark.createDataFrame(
    [("ES-01", "2026-11-03", -45.20), ("ES-01", "2026-11-05", 1250.00),
     ("ES-01", "2026-11-09", -320.00), ("ES-02", "2026-11-02", 600.00),
     ("ES-02", "2026-11-06", -75.50), ("ES-02", "2026-11-10", -980.00)],
    "cuenta STRING, fecha STRING, importe DOUBLE",
)
movimientos.createOrReplaceTempView("movimientos")

spark.sql("""
    WITH tipados AS (
        SELECT cuenta,
               CAST(fecha AS DATE) AS fecha,
               importe
        FROM movimientos
    ),
    con_saldo AS (
        SELECT cuenta, fecha, importe,
               SUM(importe) OVER (PARTITION BY cuenta ORDER BY fecha) AS saldo
        FROM tipados
    )
    SELECT cuenta, fecha, importe, ROUND(saldo, 2) AS saldo,
           saldo < 0 AS en_descubierto
    FROM con_saldo
    ORDER BY cuenta, fecha
""").show()
```

**Salida esperada:**

```plain text
+------+----------+-------+------+--------------+
|cuenta|     fecha|importe| saldo|en_descubierto|
+------+----------+-------+------+--------------+
| ES-01|2026-11-03|  -45.2| -45.2|          true|
| ES-01|2026-11-05| 1250.0|1204.8|         false|
| ES-01|2026-11-09| -320.0| 884.8|         false|
| ES-02|2026-11-02|  600.0| 600.0|         false|
| ES-02|2026-11-06|  -75.5| 524.5|         false|
| ES-02|2026-11-10| -980.0|-455.5|          true|
+------+----------+-------+------+--------------+
```

---

**Highlights:**

113. La consulta tiene **dos CTE encadenadas**: `tipados` convierte la fecha y `con_saldo` la usa para calcular el saldo. Es la misma técnica de las CTE de la parte de SQL.
114. `SUM(importe) OVER (PARTITION BY cuenta ORDER BY fecha)` es el acumulado del Ejemplo 6.3, escrito en SQL. Con `ORDER BY` y sin marco, SQL acumula desde la primera fila hasta la actual.
115. La cuenta ES-01 empieza en descubierto (-45,20 €) y sale de él con el ingreso de 1 250 €. La ES-02 entra en descubierto con el cargo de 980 €.
116. `saldo < 0 AS en_descubierto` crea directamente una columna booleana.
117. La misma consulta escrita con la API de DataFrames daría exactamente el mismo resultado. Elegir una u otra es cuestión de legibilidad y de lo que conozca el equipo.
---

## Sección 8. Escribir datos

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-025.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-026.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-027.png)

---

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-028.png)

---

### Sintaxis

```python
# RUTA y BD los define la celda de configuración (Sección 0)

df.write.mode("overwrite").parquet(f"{RUTA}/carpeta")
df.write.mode("overwrite").option("header", True).csv(f"{RUTA}/carpeta_csv")
df.write.mode("append").parquet(f"{RUTA}/carpeta")
df.write.mode("overwrite").partitionBy("mes").parquet(f"{RUTA}/carpeta_particionada")

df.write.mode("overwrite").saveAsTable(f"{BD}.mi_tabla")
spark.table(f"{BD}.mi_tabla")
spark.sql(f"SELECT * FROM{BD}.mi_tabla")
spark.sql(f"SHOW TABLES IN{BD}")
```

---

### Ejemplo 8.1 · Guardar lecturas de sensores en Parquet y en CSV

> Enunciado
Una empresa de climatización guarda las lecturas diarias de sus sensores. Se escriben en Parquet y en CSV, se vuelven a leer para comparar qué se conserva, se comprueba qué pasa al escribir sin indicar el modo y, por último, se añaden filas con `append`.

```python
from datetime import date

lecturas = spark.createDataFrame(
    [("SEN-01", date(2026, 11, 10), 21.4, True), ("SEN-02", date(2026, 11, 10), 23.9, True),
     ("SEN-03", date(2026, 11, 10), None, False)],
    "sensor STRING, fecha DATE, temperatura DOUBLE, activo BOOLEAN",
)

# 1. Escribir en Parquet y en CSV
lecturas.write.mode("overwrite").parquet(f"{RUTA}/lecturas_parquet")
lecturas.write.mode("overwrite").option("header", True).csv(f"{RUTA}/lecturas_csv")

# 2. Leer de nuevo y comparar los esquemas
print("--- Leído desde Parquet ---")
spark.read.parquet(f"{RUTA}/lecturas_parquet").printSchema()
print("--- Leído desde CSV ---")
spark.read.option("header", True).csv(f"{RUTA}/lecturas_csv").printSchema()

# 3. Modo por defecto (errorifexists): falla si la carpeta ya existe
try:
    lecturas.write.parquet(f"{RUTA}/lecturas_parquet")
except Exception:
    print("No se ha escrito: la carpeta ya existe y el modo es errorifexists")

# 4. Modo append: añade filas a lo que ya había
lecturas.write.mode("append").parquet(f"{RUTA}/lecturas_parquet")
print("Filas tras append:", spark.read.parquet(f"{RUTA}/lecturas_parquet").count())
```

**Salida esperada:**

```plain text
--- Leído desde Parquet ---
root
 |-- sensor: string (nullable = true)
 |-- fecha: date (nullable = true)
 |-- temperatura: double (nullable = true)
 |-- activo: boolean (nullable = true)

--- Leído desde CSV ---
root
 |-- sensor: string (nullable = true)
 |-- fecha: string (nullable = true)
 |-- temperatura: string (nullable = true)
 |-- activo: string (nullable = true)

No se ha escrito: la carpeta ya existe y el modo es errorifexists
Filas tras append: 6
```

---

**Highlights:**

118. Al leer el **Parquet**, el esquema es exactamente el original: `date`, `double`, `boolean`. No hace falta `inferSchema` ni definir el esquema.
119. Al leer el **CSV**, todo es `string`: el formato no guarda los tipos. Habría que volver a convertir cada columna.
120. Sin `.mode()`, el modo es `errorifexists`: como la carpeta ya existe, Spark lanza un error y **no sobrescribe** nada. Es una protección contra borrados accidentales. El error se captura con `except Exception` por el mismo motivo que en la Clase 26: su tipo cambia entre PySpark clásico y Spark Connect.
121. `append` añade las 3 filas a las 3 que había: 6 filas. Si se vuelve a ejecutar la celda, el `overwrite` del paso 1 deja otra vez 3 filas y el resultado final vuelve a ser 6.
122. `lecturas_parquet` y `lecturas_csv` son **carpetas**. Dentro hay varios ficheros `part-...`, uno por cada partición que tenía datos, y ficheros de control. Los de control cambian según el entorno: en local y Docker, `_SUCCESS` y ficheros `.crc`; en Databricks, `_SUCCESS`, `_started_...` y `_committed_...`. Se ven en la carpeta de Windows (local y Docker) o en **Catalog** → `workspace` → `clase_27` → **Volumes** → `datos` (Databricks).
123. En Docker, los ficheros `part-...` los escriben los **executors** desde los workers: por eso la carpeta tiene que ser `/opt/datos`, que existe en todos los nodos (Clase 26, Sección 4). En local en Windows, escribir ficheros necesita `winutils.exe` y `hadoop.dll`, instalados en el Tutorial 1.
124. El `NULL` de la temperatura del SEN-03 se guarda como valor vacío en el CSV, y como nulo de verdad en el Parquet.
---

### Ejemplo 8.2 · Pedidos particionados por mes y región

> Enunciado
Un mayorista guarda el histórico de pedidos para que los analistas consulten un mes concreto sin leer todo el histórico. Se escriben particionados por **mes** y **región**, se comprueba la estructura de carpetas creada y se lee solo noviembre.

```python
from pathlib import Path

from pyspark.sql import functions as F

pedidos = spark.createDataFrame(
    [("PE-1", "2026-10-28", "Norte", 180.0), ("PE-2", "2026-10-30", "Sur", 95.0),
     ("PE-3", "2026-11-02", "Norte", 240.0), ("PE-4", "2026-11-05", "Norte", 60.0),
     ("PE-5", "2026-11-07", "Sur", 310.0), ("PE-6", "2026-11-09", "Centro", 125.0)],
    "pedido STRING, fecha STRING, region STRING, importe DOUBLE",
).withColumn("mes", F.date_format(F.to_date("fecha"), "yyyy-MM"))

(pedidos.write
 .mode("overwrite")
 .partitionBy("mes", "region")
 .parquet(f"{RUTA}/pedidos_particionados"))

base = Path(f"{RUTA}/pedidos_particionados")
for carpeta_mes in sorted(p for p in base.iterdir() if p.is_dir()):
    regiones = sorted(p.name for p in carpeta_mes.iterdir() if p.is_dir())
    print(carpeta_mes.name, "->", regiones)

noviembre = spark.read.parquet(f"{RUTA}/pedidos_particionados").filter(F.col("mes") == "2026-11")
noviembre.orderBy("pedido").show()
```

**Salida esperada:**

```plain text
mes=2026-10 -> ['region=Norte', 'region=Sur']
mes=2026-11 -> ['region=Centro', 'region=Norte', 'region=Sur']
+------+----------+-------+-------+------+
|pedido|     fecha|importe|    mes|region|
+------+----------+-------+-------+------+
|  PE-3|2026-11-02|  240.0|2026-11| Norte|
|  PE-4|2026-11-05|   60.0|2026-11| Norte|
|  PE-5|2026-11-07|  310.0|2026-11|   Sur|
|  PE-6|2026-11-09|  125.0|2026-11|Centro|
+------+----------+-------+-------+------+
```

---

**Highlights:**

125. `partitionBy("mes", "region")` crea una carpeta por mes y, dentro de cada una, una carpeta por región: `mes=2026-11/region=Norte/`.
126. Solo se crean carpetas para las combinaciones que **existen**: en octubre no hubo pedidos del Centro, así que no hay carpeta `region=Centro` en `mes=2026-10`.
127. Las columnas de partición **no se guardan dentro de los ficheros**: su valor está en el nombre de la carpeta. Al leer, Spark las reconstruye y las añade **al final** del esquema; por eso `mes` y `region` aparecen después de `importe`.
128. Al filtrar por `mes == "2026-11"`, Spark solo lee la carpeta de noviembre (*partition pruning*). Con años de histórico, la diferencia de tiempo es enorme. Con `noviembre.explain()` se comprueba: en local y en Docker aparece `PartitionFilters: [... (mes = 2026-11)]` en el nodo de lectura.
129. El recorrido de carpetas se hace con `pathlib`, que funciona igual con las rutas de los tres entornos: también con `/Volumes/...` en Databricks. Se filtran solo las subcarpetas (`is_dir()`) porque Spark deja también ficheros de control, distintos en cada entorno.
130. `partitionBy()` al **escribir** no es lo mismo que `repartition()` (Clase 26, Sección 2): `repartition()` reparte las filas entre las particiones de Spark **en memoria**; `partitionBy()` organiza los ficheros **en carpetas** en el disco.
---

### Ejemplo 8.3 · Una tabla de tarifas de envío en el catálogo

> Enunciado
El equipo de e-commerce mantiene una tabla con el coste de envío por zona, que usan otros notebooks y los informes de negocio. Se crea la tabla, se añade una zona nueva (Portugal), se comprueba que está registrada en el catálogo y se consulta con la API de DataFrames y con SQL.

```python
tarifas = spark.createDataFrame(
    [("ES-PEN", "Península", 4.95), ("ES-BAL", "Baleares", 8.50), ("ES-CAN", "Canarias", 12.90)],
    "zona STRING, descripcion STRING, coste_envio DOUBLE",
)

# 1. Crear (o sustituir) la tabla
tarifas.write.mode("overwrite").saveAsTable(f"{BD}.tarifas_envio")

# 2. Añadir filas nuevas
nuevas = spark.createDataFrame([("PT-CON", "Portugal", 9.75)], tarifas.schema)
nuevas.write.mode("append").saveAsTable(f"{BD}.tarifas_envio")

# 3. Comprobar que la tabla está en el catálogo
tablas = [fila.tableName for fila in spark.sql(f"SHOW TABLES IN{BD}").collect()]
print("¿Está registrada la tabla?", "tarifas_envio" in tablas)

# 4. Leer la tabla con la API de DataFrames y con SQL
tabla = spark.table(f"{BD}.tarifas_envio")
print("Filas en la tabla:", tabla.count())
tabla.orderBy("coste_envio").show()

spark.sql(f"""
    SELECT zona, coste_envio
    FROM{BD}.tarifas_envio
    WHERE coste_envio > 9
    ORDER BY coste_envio DESC
""").show()
```

**Salida esperada:**

```plain text
¿Está registrada la tabla? True
Filas en la tabla: 4
+------+-----------+-----------+
|  zona|descripcion|coste_envio|
+------+-----------+-----------+
|ES-PEN|  Península|       4.95|
|ES-BAL|   Baleares|        8.5|
|PT-CON|   Portugal|       9.75|
|ES-CAN|   Canarias|       12.9|
+------+-----------+-----------+

+------+-----------+
|  zona|coste_envio|
+------+-----------+
|ES-CAN|       12.9|
|PT-CON|       9.75|
+------+-----------+
```

---

**Highlights:**

131. `saveAsTable(f"{BD}.tarifas_envio")` crea la tabla `tarifas_envio` en la base de datos de la clase: `workspace.clase_27` en Databricks y `clase_27` en local y en Docker.
132. A diferencia de una vista temporal, la tabla **guarda los datos** y sigue existiendo al cerrar el notebook. En local y en Docker, cualquier notebook con `enableHiveSupport()` puede leerla; en Databricks, cualquier notebook del workspace.
133. `mode("overwrite")` en el paso 1 hace que la celda se pueda ejecutar varias veces: siempre empieza con las 3 tarifas y termina con 4.
134. `nuevas` se crea con `tarifas.schema`: el mismo esquema de la tabla. Al añadir con `append`, las columnas tienen que coincidir.
135. `SHOW TABLES` devuelve un DataFrame con una fila por tabla. La columna con el nombre de la base de datos se llama `namespace` en local y en Docker, y `database` en Databricks; la columna `tableName` existe en los tres. Por eso se usa solo esa.
136. La consulta SQL es un **f-string**: `{BD}` se sustituye por el nombre de la base de datos antes de enviar la consulta a Spark. Es la forma de escribir un SQL que funcione en los tres entornos.
137. En Databricks, la tabla es **Delta** y aparece en **Catalog** → `workspace` → `clase_27` → **Tables**, con su esquema, una muestra de los datos y, en la pestaña **History**, una línea por cada escritura: el `overwrite` y el `append` de esta celda. Ese historial es el registro de transacciones de Delta Lake.
138. En local y en Docker, los ficheros Parquet de la tabla están en la carpeta `warehouse\clase_27.db\tarifas_envio`. No se modifican a mano: se cambia la tabla siempre a través de Spark.
---

## Sección 9. Un pipeline completo: de los ficheros a las tablas finales

### Definición

![Imagen](images/clase-27-pyspark-agregaciones-joins-ventanas-y-escritura-de-datos/image-029.png)

---

### Sintaxis

```python
crudo = spark.read.csv(ruta, header=True)                       # 1. extracción
limpio = crudo.dropDuplicates([...]).withColumn(...).filter(...) # 2. limpieza
huerfanos = limpio.join(dimension, on="clave", how="left_anti") # 3. integridad
enriquecido = limpio.join(F.broadcast(dimension), on="clave")    # 4. enriquecimiento
resumen = enriquecido.groupBy(...).agg(...)                      # 5. agregación
resumen.write.mode("overwrite").saveAsTable(f"{BD}.tabla_final") # 6. carga
```

---

### Ejemplo 9.1 · Ventas de una tienda online de electrodomésticos

> Enunciado
Una tienda online de electrodomésticos recibe cada noche dos ficheros:

- `raw_lineas_pedido.csv`: las líneas de pedido exportadas de la web, con datos sucios: SKU en minúsculas y con espacios, unidades escritas en letra, una línea duplicada, una línea sin fecha y una venta de un SKU que no existe.
- `raw_catalogo.json`: el catálogo del ERP, con el nombre y la categoría de cada producto.
Se quieren dos tablas finales para el equipo de negocio:

1. `ventas_categoria_mes`: unidades y facturación por categoría y mes.
2. `top_producto_categoria`: el producto con más facturación de cada categoría.
Además, el pipeline debe informar de las líneas con un SKU que no está en el catálogo.

```python
from pathlib import Path

from pyspark.sql import functions as F
from pyspark.sql.functions import col
from pyspark.sql.window import Window

# 0. Ficheros de origen: exportación de la tienda online y catálogo del ERP
Path(f"{RUTA}/raw_lineas_pedido.csv").write_text(
    "id_linea,fecha,sku,unidades,precio\n"
    "L-001,2026-10-04,frig-01,1,649.00\n"
    "L-002,2026-10-04, LAV-02 ,2,429.00\n"
    "L-003,2026-10-11,MIC-03,3,89.90\n"
    "L-004,2026-10-11,MIC-03,tres,89.90\n"
    "L-005,2026-10-19,LAV-02,1,429.00\n"
    "L-002,2026-10-04, LAV-02 ,2,429.00\n"
    "L-006,2026-11-02,FRIG-01,2,649.00\n"
    "L-007,2026-11-02,ASP-04,4,159.00\n"
    "L-008,2026-11-09,MIC-03,5,89.90\n"
    "L-009,2026-11-15,XXX-99,1,99.00\n"
    "L-010,2026-11-20,ASP-04,1,159.00\n"
    "L-011,,LAV-02,1,429.00\n",
    encoding="utf-8",
)
Path(f"{RUTA}/raw_catalogo.json").write_text(
    '{"sku": "FRIG-01", "producto": "Frigorífico combi", "categoria": "Gran electrodoméstico"}\n'
    '{"sku": "LAV-02", "producto": "Lavadora 9 kg", "categoria": "Gran electrodoméstico"}\n'
    '{"sku": "MIC-03", "producto": "Microondas", "categoria": "Pequeño electrodoméstico"}\n'
    '{"sku": "ASP-04", "producto": "Aspiradora sin cable", "categoria": "Pequeño electrodoméstico"}\n'
    '{"sku": "HOR-05", "producto": "Horno multifunción", "categoria": "Gran electrodoméstico"}\n',
    encoding="utf-8",
)

# 1. EXTRACCIÓN
lineas_raw = spark.read.csv(f"{RUTA}/raw_lineas_pedido.csv", header=True)
catalogo = spark.read.json(f"{RUTA}/raw_catalogo.json")
print("Líneas leídas:", lineas_raw.count(), "| productos en catálogo:", catalogo.count())

# 2. LIMPIEZA
lineas = (
    lineas_raw
    .dropDuplicates(["id_linea"])
    .withColumn("sku", F.upper(F.trim(col("sku"))))
    .withColumn("fecha", F.to_date("fecha"))
    .withColumn("unidades", col("unidades").try_cast("int"))
    .withColumn("precio", col("precio").try_cast("double"))
    .filter(col("fecha").isNotNull() & col("unidades").isNotNull() & col("precio").isNotNull())
)
print("Líneas válidas:", lineas.count())

# 3. CONTROL DE INTEGRIDAD: productos que no están en el catálogo
desconocidas = lineas.join(catalogo, on="sku", how="left_anti")
print("Líneas con SKU desconocido:", [f.id_linea for f in desconocidas.collect()])

# 4. ENRIQUECIMIENTO
ventas = (
    lineas
    .join(F.broadcast(catalogo), on="sku", how="inner")
    .withColumn("importe", F.round(col("unidades") * col("precio"), 2))
    .withColumn("mes", F.date_format("fecha", "yyyy-MM"))
)

# 5. AGREGACIÓN: ventas por categoría y mes
por_categoria_mes = (
    ventas
    .groupBy("categoria", "mes")
    .agg(F.sum("unidades").alias("unidades"),
         F.round(F.sum("importe"), 2).alias("facturacion"))
    .orderBy("categoria", "mes")
)
por_categoria_mes.show(truncate=False)

# 6. RANKING: producto más vendido (en importe) de cada categoría
ventana = Window.partitionBy("categoria").orderBy(col("facturacion").desc())
top_productos = (
    ventas
    .groupBy("categoria", "producto")
    .agg(F.round(F.sum("importe"), 2).alias("facturacion"))
    .withColumn("puesto", F.dense_rank().over(ventana))
    .filter(col("puesto") == 1)
    .drop("puesto")
    .orderBy("categoria")
)
top_productos.show(truncate=False)

# 7. CARGA: tablas de la capa final
por_categoria_mes.write.mode("overwrite").saveAsTable(f"{BD}.ventas_categoria_mes")
top_productos.write.mode("overwrite").saveAsTable(f"{BD}.top_producto_categoria")
print("Filas en ventas_categoria_mes:", spark.table(f"{BD}.ventas_categoria_mes").count())
print("Filas en top_producto_categoria:", spark.table(f"{BD}.top_producto_categoria").count())
```

**Salida esperada:**

```plain text
Líneas leídas: 12 | productos en catálogo: 5
Líneas válidas: 9
Líneas con SKU desconocido: ['L-009']
+------------------------+-------+--------+-----------+
|categoria               |mes    |unidades|facturacion|
+------------------------+-------+--------+-----------+
|Gran electrodoméstico   |2026-10|4       |1936.0     |
|Gran electrodoméstico   |2026-11|2       |1298.0     |
|Pequeño electrodoméstico|2026-10|3       |269.7      |
|Pequeño electrodoméstico|2026-11|10      |1244.5     |
+------------------------+-------+--------+-----------+

+------------------------+--------------------+-----------+
|categoria               |producto            |facturacion|
+------------------------+--------------------+-----------+
|Gran electrodoméstico   |Frigorífico combi   |1947.0     |
|Pequeño electrodoméstico|Aspiradora sin cable|795.0      |
+------------------------+--------------------+-----------+

Filas en ventas_categoria_mes: 4
Filas en top_producto_categoria: 2
```

---

**Highlights:**

139. Seguimiento de las filas: se leen **12**; `dropDuplicates()` quita la segunda `L-002` y quedan 11; el filtro descarta `L-004` (unidades `tres`) y `L-011` (sin fecha), y quedan **9**.
140. `upper(trim(...))` convierte `frig-01` en `FRIG-01` y `" LAV-02 "` en `LAV-02`. Sin esta limpieza, el join con el catálogo **fallaría en silencio**: esas líneas no encontrarían pareja y desaparecerían del informe.
141. El control con `left_anti` detecta `L-009`, con el SKU `XXX-99`. El join `inner` posterior la deja fuera; el control sirve para que no desaparezca **sin que nadie se entere**.
142. El catálogo se une con `broadcast()`: tiene 5 filas, frente a las millones de líneas que tendría una tienda real.
143. El Horno multifunción está en el catálogo pero no tiene ventas: no aparece en ninguna tabla final, porque el join es `inner` y se parte de las ventas.
144. Comprobación: Gran electrodoméstico en octubre = 649 + 2 × 429 + 429 = 1 936 €. El Frigorífico combi suma 649 + 1 298 = 1 947 € y supera a la Lavadora (858 + 429 = 1 287 €).
145. `ventas` se usa dos veces: para el resumen por mes y para el ranking. Cada `show()`, `count()` y `saveAsTable()` es una acción y vuelve a ejecutar el plan desde los ficheros (Clase 26, Sección 5).
146. El `orderBy()` de `por_categoria_mes` sirve para mostrarla ordenada, pero **una tabla no guarda un orden**: al consultarla, si importa el orden, hay que volver a escribir `ORDER BY` u `orderBy()`.
147. Tras ejecutar la celda, las dos tablas están registradas en el catálogo y se pueden consultar desde otro notebook: en Databricks, en **Catalog** → `workspace` → `clase_27`; en local y en Docker, desde cualquier notebook con `enableHiveSupport()`, también después de reiniciar el equipo o el clúster.
---

### Cerrar la sesión

> Al terminar la clase, en local y en Docker se cierra la sesión para liberar los núcleos y el catálogo de Hive, que solo admite una sesión a la vez:

```python
if ENTORNO != "databricks":
    spark.stop()
```

En Databricks no se llama a `spark.stop()`: la sesión la gestiona la plataforma.

---

## Sección 10. Cuadro de decisiones

| Situación | Herramienta recomendada |
| --- | --- |
| Usar el mismo notebook con tablas en los tres entornos | La celda de configuración de la Sección 0, que define `spark`, `RUTA` y `BD` |
| Tablas persistentes en local o en Docker | `SparkSession.builder...enableHiveSupport()` y comprobar `Catálogo: hive` |
| Tablas persistentes en Databricks | Unity Catalog: `catalogo.esquema.tabla`, sin configurar nada |
| Escribir el nombre de una tabla que funcione en los tres entornos | `f"{BD}.nombre_tabla"` |
| Un total, una media o un recuento de todo el DataFrame | `df.agg(F.sum(...), F.avg(...), ...)` |
| Usar un resultado agregado como número de Python | `df.agg(...).first()[0]` o `fila.nombre_columna` |
| Contar filas | `F.count("*")` |
| Contar valores informados de una columna | `F.count("columna")` |
| Contar valores distintos | `F.countDistinct("columna")` |
| Tratar los nulos como 0 en un cálculo | `F.coalesce(col("x"), F.lit(0))` |
| Totales por grupo | `groupBy(...).agg(...)` |
| Filtrar antes de agrupar (`WHERE`) | `filter()` antes de `groupBy()` |
| Filtrar grupos según un agregado (`HAVING`) | `filter()` después de `agg()` |
| Que el resultado de un `groupBy()` salga siempre en el mismo orden | Añadir `orderBy()` |
| Número de filas por grupo, rápido | `groupBy(...).count()` |
| Lista de valores de cada grupo | `F.array_sort(F.collect_list(...))` |
| Valores distintos de cada grupo | `F.array_sort(F.collect_set(...))` y `F.size()` para contarlos |
| Varios recuentos con condiciones distintas en una sola pasada | `F.sum(F.when(cond, 1).otherwise(0))` |
| Media solo de las filas que cumplen una condición | `F.avg(F.when(cond, col("x")))`, sin `otherwise()` |
| Convertir valores de una columna en columnas | `groupBy(...).pivot("col", [valores]).agg(...)` |
| Rellenar los nulos de un resultado | `fillna(valor)` |
| Convertir un texto `yyyy-MM-dd` en fecha | `F.to_date("col")` |
| Convertir un texto con otro formato | `F.to_date("col", "dd/MM/yyyy")` o `F.to_timestamp("col", "dd/MM/yyyy HH:mm")` |
| Agrupar por mes | `groupBy(F.date_format("fecha", "yyyy-MM").alias("mes"))` |
| Día de la semana | `F.dayofweek()` (1 = domingo, 7 = sábado) |
| Días entre dos fechas | `F.datediff(fin, inicio)` |
| Sumar días a una fecha | `F.date_add(fecha, n)` |
| Añadir a cada fila datos de otra tabla | `join(..., how="inner")` o `how="left"` si no se quiere perder ninguna fila |
| Conservar todas las filas de los dos lados | `how="full"` |
| Filas que tienen pareja en otra tabla, sin duplicarlas | `how="left_semi"` |
| Filas sin pareja en otra tabla (control de integridad) | `how="left_anti"` |
| Claves con nombres distintos | `df1.join(df2, df1.a == df2.b)` |
| Unir la misma tabla dos veces | `alias()` en cada uso y `col("alias.columna")` |
| Unir con una tabla pequeña | `F.broadcast(df_pequeno)` |
| Quedarse con la versión más reciente de cada clave | `row_number()` sobre `Window.partitionBy(clave).orderBy(fecha.desc())` y filtrar 1 |
| Ranking sin empates | `F.row_number()`, con un criterio de desempate en `orderBy()` |
| Ranking con empates, como una clasificación | `F.rank()` |
| Top N con empates | `F.dense_rank()` y filtrar `<= N` |
| Comparar con la fila anterior | `F.lag("col", 1).over(ventana_ordenada)` |
| Acumulado | `F.sum(...).over(ventana.rowsBetween(Window.unboundedPreceding, Window.currentRow))` |
| Media móvil | `F.avg(...).over(ventana.rowsBetween(-n, 0))` |
| Consultar un DataFrame con SQL | `createOrReplaceTempView()` + `spark.sql()` |
| SQL que funcione igual en Databricks y en Jupyter | `spark.sql(f"... {BD}.tabla ...")`, no celdas `%sql` |
| Una expresión SQL dentro de la API | `selectExpr()` o `F.expr()` |
| Guardar ficheros para otros sistemas | `df.write.mode(...).parquet(f"{RUTA}/...")` |
| Guardar un fichero que se abrirá en una hoja de cálculo | `df.write.option("header", True).csv(f"{RUTA}/...")` |
| Sustituir lo que había | `mode("overwrite")` |
| Añadir a lo que había | `mode("append")` |
| Protegerse de sobrescribir por error | No indicar el modo (`errorifexists`) |
| Consultas que siempre filtran por fecha o mes | `partitionBy("mes")` al escribir |
| Datos que otros notebooks o informes consultarán | `saveAsTable(f"{BD}.tabla")` |
| Comprobar que una tabla existe | `"tabla" in [f.tableName for f in spark.sql(f"SHOW TABLES IN {BD}").collect()]` |
| Leer una tabla | `spark.table(f"{BD}.tabla")` o `spark.sql(f"SELECT ... FROM {BD}.tabla")` |
| Ver el historial de escrituras de una tabla en Databricks | **Catalog** → tabla → pestaña **History** |
| Liberar los recursos al terminar en local o en Docker | `spark.stop()` |

