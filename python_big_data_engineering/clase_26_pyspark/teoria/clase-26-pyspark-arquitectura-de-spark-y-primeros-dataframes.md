# 📋Clase 26 - PySpark: Arquitectura de Spark y primeros DataFrames

# Introducción

---

---

### Celda de configuración común

> Es la **primera celda** del notebook. Detecta el entorno, crea la `SparkSession` si hace falta y define la variable `RUTA` con la carpeta de datos de la clase. Todos los ejemplos usan `spark` y `RUTA`, así que esta celda se ejecuta **siempre antes** que las demás (y de nuevo después de reiniciar el kernel).

---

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

# 2. SparkSession: en Databricks ya existe; en los otros dos se crea
if ENTORNO != "databricks":
    from pyspark.sql import SparkSession

    builder = SparkSession.builder.appName("clase_26")
    if ENTORNO == "local":
        builder = builder.master("local[*]")
        if os.name == "nt":       # Windows: caché de JARs aislada del Tutorial 1
            builder = builder.config("spark.jars.ivy", "C:/SparkLocal/tools/cache/ivy2")
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")                     # menos mensajes en la consola
    spark.conf.set("spark.sql.repl.eagerEval.enabled", True)    # display(df) dibuja una tabla

# 3. Carpeta de datos de la clase
if ENTORNO == "databricks":
    spark.sql("CREATE VOLUME IF NOT EXISTS workspace.default.clase_26")
    RUTA = "/Volumes/workspace/default/clase_26"
elif ENTORNO == "docker":
    RUTA = "/opt/datos/clase_26"
elif os.name == "nt":
    RUTA = "C:/SparkLocal/workspace/datos/clase_26"
else:
    RUTA = str(Path.home() / "spark_datos" / "clase_26")       # por si alguien usa Linux o macOS

Path(RUTA).mkdir(parents=True, exist_ok=True)

print("Entorno:", ENTORNO)
print("Versión de Spark:", spark.version)
print("Carpeta de datos:", RUTA)
if ENTORNO != "databricks":
    print("Master:", spark.sparkContext.master)
```

**Salida esperada** (una de las tres):

```plain text
# Databricks Serverless
Entorno: databricks
Versión de Spark: 4.x.x        (la que tenga Databricks en ese momento)
Carpeta de datos: /Volumes/workspace/default/clase_26

# Tutorial 1: Spark local en Windows
Entorno: local
Versión de Spark: 4.1.4
Carpeta de datos: C:/SparkLocal/workspace/datos/clase_26
Master: local[*]

# Tutorial 2: clúster Docker
Entorno: docker
Versión de Spark: 4.1.4
Carpeta de datos: /opt/datos/clase_26
Master: spark://spark-master:7077
```

---

**Highlights:**

1. **Detección del entorno.** Databricks define la variable de entorno `DATABRICKS_RUNTIME_VERSION`. La carpeta `/opt/datos` solo existe en los contenedores del Tutorial 2. Si no se cumple ninguna de las dos condiciones, se trata del Spark local del Tutorial 1. Si la detección fallara, basta con escribir el valor a mano: `ENTORNO = "local"`.
2. **Local (Tutorial 1).** `master("local[*]")` arranca Spark en el propio equipo, con tantos hilos de executor como núcleos tenga la CPU. `spark.jars.ivy` es la misma opción que se usó en la prueba de verificación del Tutorial 1. Las variables `JAVA_HOME`, `SPARK_HOME`, `HADOOP_HOME` y `PYSPARK_PYTHON` ya las pone el kernel **PySpark 4.1.4 (Python 3.12)**: si se elige otro kernel, la celda falla.
3. **Docker (Tutorial 2).** No se indica el master: `getOrCreate()` lo toma de `spark-defaults.conf` (`spark://spark-master:7077`, 3 executors de 1 núcleo y 1 GB). La primera celda tarda unos segundos más porque el master tiene que arrancar los executors en los workers.
4. **Por qué ****`/opt/datos`**** en Docker.** Los ficheros los leen los **executors**, que están en los contenedores de los workers. La carpeta de los notebooks (`/home/spark/notebooks`) solo existe en el contenedor `jupyter`: un CSV guardado ahí provocaría un error `FileNotFoundException` en los workers. `/opt/datos` está montada con la misma ruta en los cinco contenedores.
5. **Databricks.** Solo se crea el volumen `clase_26` (si ya existe, no hace nada). La sesión no se toca.
6. `spark.sql.repl.eagerEval.enabled` hace que `display(df)` (y un DataFrame escrito solo al final de una celda) se muestre en Jupyter como una **tabla HTML** con las primeras 20 filas. En Databricks no hace falta: `display()` ya es interactivo.
7. `Path(RUTA).mkdir(parents=True, exist_ok=True)` crea la carpeta si no existe y no hace nada si ya existe. `pathlib` funciona igual con `/Volumes/...`, con `C:/...` y con `/opt/datos/...`.
8. **Al terminar de trabajar** en local o en Docker, ejecuta en una celda final:
```python
if ENTORNO != "databricks":
    spark.stop()
```

En Docker es especialmente importante: mientras la sesión está abierta, el notebook reserva 3 de los 6 núcleos del clúster aunque no esté ejecutando nada.
---

## Sección 1. ¿Qué es Apache Spark?

---

### Ejemplo 1.1 · La primera celda de Spark

> Antes de procesar datos, se comprueba que el notebook está conectado a Spark: qué es el objeto `spark`, si la versión es Spark 4 o superior, y se genera un primer DataFrame con `spark.range()`, que crea una columna `id` con una secuencia de números. Se muestra de las dos formas disponibles en Databricks.

---

```python
print("Tipo del objeto spark:", type(spark).__name__)
print("¿Spark 4 o superior?", int(spark.version.split(".")[0]) >= 4)

numeros = spark.range(1, 6)
numeros.show()
display(numeros)
```

**Salida esperada:**

```plain text
Tipo del objeto spark: SparkSession
¿Spark 4 o superior? True
+---+
| id|
+---+
|  1|
|  2|
|  3|
|  4|
|  5|
+---+
```

---

---

**Highlights:**

9. La primera acción del notebook tarda unos segundos: Databricks tiene que **asignar el cómputo Serverless**, el Spark local tiene que arrancar la JVM y el clúster Docker, arrancar los executors en los workers. Las siguientes celdas son mucho más rápidas.
10. `spark.version` devuelve un texto como `"4.1.4"`. Se separa por los puntos y se compara el primer número para no depender de la versión exacta, que es distinta en cada entorno (y que Databricks actualiza periódicamente).
11. `spark.range(1, 6)` funciona como `range()` de Python: incluye el 1 y excluye el 6. Pero no devuelve una lista, sino un **DataFrame** con una columna llamada `id`.
12. `show()` dibuja el DataFrame como texto: es la forma estándar de Spark y da **la misma salida en los tres entornos**. Por eso las salidas esperadas de esta clase se muestran con `show()`.
13. `display()` en Databricks genera una tabla que se puede ordenar, filtrar, descargar y convertir en gráfico. En Jupyter, `display()` es una función de IPython que, gracias a `spark.sql.repl.eagerEval.enabled` (Sección 0), muestra una tabla HTML sencilla con las primeras filas. Sin esa opción, solo mostraría el texto `DataFrame[id: bigint]`.
14. En Databricks **no se llama** a `spark.stop()`: la sesión la gestiona la plataforma. En local y en Docker se llama al **terminar** la sesión de trabajo, no después de cada celda.
---

## Sección 2. Arquitectura de Spark

### Definición

> Una aplicación de Spark tiene estas piezas:

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-001.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-002.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-003.png)

---

**Dónde se ejecuta Spark**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-004.png)

**Las piezas de la arquitectura en los tres entornos del curso**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-005.png)

---

> En Serverless no se ven ni se configuran el driver ni los executors, pero **siguen existiendo**. En el clúster Docker sí se ven: es el entorno que más se parece a un clúster real. En los tres, los conceptos de partición, tarea, job y stage son los mismos y son los que explican por qué un proceso es rápido o lento.

---

### Sintaxis

```python
from pyspark.sql import functions as F

spark.range(inicio, fin, numPartitions=4)          # DataFrame con 4 particiones
df.repartition(8)                                  # nuevo DataFrame con 8 particiones
df.select(F.spark_partition_id())                  # número de partición de cada fila
```

> En PySpark clásico (Tutoriales 1 y 2), el número de particiones también se puede consultar con `df.rdd.getNumPartitions()`. En Databricks Serverless `df.rdd` no está disponible, así que en esta clase se cuenta con `F.spark_partition_id()`, que funciona en los tres entornos.

---

### Ejemplo 2.1 · Particiones de un millón de transacciones

> Un banco quiere procesar un millón de transacciones de tarjeta. Se generan repartidas en **4 particiones** y se comprueba cuántas particiones tiene el DataFrame. Después se reparten en 8 con `repartition()`.

> Para contar las particiones se define una función que obtiene el número de partición de cada fila, se queda con los valores distintos y los cuenta.

```python
from pyspark.sql import functions as F

def contar_particiones(df):
    return df.select(F.spark_partition_id().alias("particion")).distinct().count()

transacciones = spark.range(0, 1_000_000, numPartitions=4)
print("Filas:", transacciones.count())
print("Particiones iniciales:", contar_particiones(transacciones))

repartidas = transacciones.repartition(8)
print("Particiones tras repartition(8):", contar_particiones(repartidas))
print("Particiones del DataFrame original:", contar_particiones(transacciones))
```

**Salida esperada:**

```plain text
Filas: 1000000
Particiones iniciales: 4
Particiones tras repartition(8): 8
Particiones del DataFrame original: 4
```

---

**Highlights:**

15. `numPartitions=4` fija el número de particiones y hace que la salida sea **igual en los tres entornos**. Sin él, Spark elige el número según los núcleos disponibles: en local, los núcleos de tu CPU; en Docker, 3 (los núcleos de la aplicación); en Databricks, lo que asigne el cómputo Serverless.
16. `1_000_000` es un número entero normal de Python. Los guiones bajos solo sirven para leerlo mejor.
17. `repartition(8)` **no modifica** `transacciones`: devuelve un DataFrame **nuevo** con 8 particiones. Los DataFrames de Spark son **inmutables**, igual que las tuplas de Python.
18. `F.spark_partition_id()` devuelve, para cada fila, el número de la partición en la que está (0, 1, 2…). Contando los valores distintos se sabe cuántas particiones tienen datos.
19. `contar_particiones()` es una **función de Python normal** (Clase 21) que recibe un DataFrame y devuelve un número: el código de PySpark se organiza en funciones igual que cualquier otro código.
20. `distinct()` y `alias()` se explican en las Secciones 6 y 7.
21. En Docker hay 3 núcleos para 4 particiones: Spark lanza 3 tareas a la vez y la cuarta cuando una termina. En local, con una CPU de 8 núcleos, las 4 tareas se ejecutan en la misma oleada.
22. Solo en local y en Docker (no en Serverless) se puede comprobar el resultado con `transacciones.rdd.getNumPartitions()`, que devuelve `4` sin lanzar ningún job.
---

### Ejemplo 2.2 · Ver el trabajo de Spark

> Un equipo de e-commerce genera dos millones de pedidos de prueba y lanza dos recuentos. Después revisa qué trabajo ha hecho Spark para obtenerlos, con la herramienta de su entorno.

```python
from pyspark.sql import functions as F

pedidos = spark.range(0, 2_000_000).withColumn("importe", (F.col("id") % 500) * 1.5)

print("Pedidos:", pedidos.count())
print("Pedidos de más de 700 €:", pedidos.filter(F.col("importe") > 700).count())
```

**Salida esperada:**

```plain text
Pedidos: 2000000
Pedidos de más de 700 €: 132000
```

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-006.png)

---

**Highlights:**

23. Cada `count()` es una **acción** y genera su **propia consulta**: por eso aparecen dos.
24. `withColumn()` añade una columna calculada (Sección 6). `F.col("id") % 500` es el resto de dividir entre 500, así que los importes van de 0 a 748,5 € y se repiten.
25. Solo los restos de 467 a 499 superan los 700 €: 33 valores de cada 500. En 2 000 000 de filas hay 4 000 bloques de 500, y 33 × 4 000 = 132 000.
26. En Databricks Serverless no existe la Spark UI: su equivalente es **See performance** y el **historial de consultas** (*Query History*) del menú lateral. En local y en Docker, la Spark UI solo está disponible **mientras la sesión está abierta**: tras `spark.stop()`, `http://localhost:4040` deja de responder.
27. En la pestaña **Stages** de la Spark UI de Docker se ve cómo se reparten las tareas entre los tres executors: es la forma de comprobar que el trabajo se distribuye de verdad.
28. El perfil de consulta (Databricks) y la pestaña **SQL / DataFrame** (Spark UI) son las herramientas principales para entender por qué un proceso tarda: se usarán a fondo en las clases de optimización.
---

## Sección 3. DataFrames y esquemas

### Definición

> Un **DataFrame** de Spark es una **tabla distribuida**: un conjunto de **filas** con **columnas con nombre**, en el que cada columna tiene un **tipo de dato**. Sus filas están repartidas en particiones entre los executors.

> Características:
- **Inmutable**: ninguna operación modifica un DataFrame; todas devuelven uno nuevo.
- **Perezoso**: definir operaciones no ejecuta nada hasta que se pide un resultado (Sección 5).
- **Con esquema**: la descripción de sus columnas, sus tipos y si admiten nulos.

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-007.png)

---

**Tipos de datos más usados**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-008.png)

---

**Inferir o definir el esquema**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-009.png)

---

### Sintaxis

```python
# Desde una lista de tuplas y una lista de nombres (esquema inferido)
df = spark.createDataFrame(lista_de_tuplas, ["col1", "col2"])

# Con esquema explícito como texto DDL
df = spark.createDataFrame(lista_de_tuplas, "col1 STRING NOT NULL, col2 INT")

# Con esquema explícito como StructType
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
esquema = StructType([
    StructField("col1", StringType(), nullable=False),
    StructField("col2", IntegerType(), nullable=True),
])
df = spark.createDataFrame(lista_de_tuplas, esquema)

df.printSchema()                        # muestra el esquema en forma de árbol
df.schema                               # el esquema como objeto StructType
df.columns                              # lista de nombres de columna
df.dtypes                               # lista de (nombre, tipo)
df.show(n=20, truncate=True, vertical=False)
```

---

### Ejemplo 3.1 · Catálogo de productos de una tienda de electrónica

> Una tienda online de electrónica tiene su catálogo en una lista de tuplas de Python. Se convierte en un DataFrame de Spark con esquema inferido y se inspecciona: esquema, contenido, columnas, tipos y número de filas.

```python
productos = [
    ("SKU-101", "Auriculares Bluetooth", "Audio", 59.90, 120),
    ("SKU-102", "Teclado mecánico", "Periféricos", 89.00, 45),
    ("SKU-103", "Monitor 27 pulgadas", "Pantallas", 249.99, 18),
    ("SKU-104", "Ratón inalámbrico", "Periféricos", 24.50, 300),
]
columnas = ["sku", "nombre", "categoria", "precio", "stock"]

catalogo = spark.createDataFrame(productos, columnas)

catalogo.printSchema()
catalogo.show()
print("Columnas:", catalogo.columns)
print("Tipos:", catalogo.dtypes)
print("Número de productos:", catalogo.count())
```

**Salida esperada:**

```plain text
root
 |-- sku: string (nullable = true)
 |-- nombre: string (nullable = true)
 |-- categoria: string (nullable = true)
 |-- precio: double (nullable = true)
 |-- stock: long (nullable = true)

+-------+--------------------+-----------+------+-----+
|    sku|              nombre|  categoria|precio|stock|
+-------+--------------------+-----------+------+-----+
|SKU-101|Auriculares Bluet...|      Audio|  59.9|  120|
|SKU-102|    Teclado mecánico|Periféricos|  89.0|   45|
|SKU-103| Monitor 27 pulgadas|  Pantallas|249.99|   18|
|SKU-104|   Ratón inalámbrico|Periféricos|  24.5|  300|
+-------+--------------------+-----------+------+-----+

Columnas: ['sku', 'nombre', 'categoria', 'precio', 'stock']
Tipos: [('sku', 'string'), ('nombre', 'string'), ('categoria', 'string'), ('precio', 'double'), ('stock', 'bigint')]
Número de productos: 4
```

---

**Highlights:**

29. Cada **tupla** es una fila y cada posición de la tupla, una columna. La lista `columnas` da los nombres en el mismo orden.
30. Spark ha inferido `stock` como `long` (`bigint`), no como `int`: al inferir, todos los enteros de Python se convierten en `LongType`, que ocupa el doble.
31. `nullable = true` indica que la columna admite valores nulos. Al inferir, todas las columnas lo admiten.
32. `show()` recorta los textos de más de **20 caracteres** y añade `...`: `Auriculares Bluet...`. Los números se alinean a la derecha.
33. `columns` y `dtypes` son **atributos** (sin paréntesis) y devuelven listas normales de Python. `count()` es un **método** que lanza un trabajo de Spark.
---

### Ejemplo 3.2 · Esquema inferido frente a esquema explícito

> El departamento de pedidos de un distribuidor mayorista necesita que la columna `unidades` sea un entero de 32 bits (`int`) y que `id_pedido` no pueda ser nula. Se compara el esquema inferido con dos formas de definirlo explícitamente: con `StructType` y con texto **DDL** (*Data Definition Language*).

```python
from datetime import date

from pyspark.sql.types import (StructType, StructField, StringType,
                               IntegerType, DoubleType, DateType)

pedidos = [
    ("PED-5001", "Ferretería Ruiz", 3, 149.50, date(2026, 11, 2)),
    ("PED-5002", "Bodegas Sol", 12, 1320.00, date(2026, 11, 3)),
    ("PED-5003", "Talleres Norte", 1, 89.90, date(2026, 11, 3)),
]

# 1. Esquema inferido
inferido = spark.createDataFrame(pedidos, ["id_pedido", "cliente", "unidades", "importe", "fecha"])
print("--- Esquema inferido ---")
inferido.printSchema()

# 2. Esquema explícito con StructType
esquema = StructType([
    StructField("id_pedido", StringType(), nullable=False),
    StructField("cliente", StringType(), nullable=True),
    StructField("unidades", IntegerType(), nullable=True),
    StructField("importe", DoubleType(), nullable=True),
    StructField("fecha", DateType(), nullable=True),
])
explicito = spark.createDataFrame(pedidos, esquema)
print("--- Esquema con StructType ---")
explicito.printSchema()

# 3. Esquema explícito como texto DDL
ddl = "id_pedido STRING NOT NULL, cliente STRING, unidades INT, importe DOUBLE, fecha DATE"
con_ddl = spark.createDataFrame(pedidos, ddl)
print("--- Esquema con DDL ---")
con_ddl.printSchema()
con_ddl.show()
```

**Salida esperada:**

```plain text
--- Esquema inferido ---
root
 |-- id_pedido: string (nullable = true)
 |-- cliente: string (nullable = true)
 |-- unidades: long (nullable = true)
 |-- importe: double (nullable = true)
 |-- fecha: date (nullable = true)

--- Esquema con StructType ---
root
 |-- id_pedido: string (nullable = false)
 |-- cliente: string (nullable = true)
 |-- unidades: integer (nullable = true)
 |-- importe: double (nullable = true)
 |-- fecha: date (nullable = true)

--- Esquema con DDL ---
root
 |-- id_pedido: string (nullable = false)
 |-- cliente: string (nullable = true)
 |-- unidades: integer (nullable = true)
 |-- importe: double (nullable = true)
 |-- fecha: date (nullable = true)

+---------+---------------+--------+-------+----------+
|id_pedido|        cliente|unidades|importe|     fecha|
+---------+---------------+--------+-------+----------+
| PED-5001|Ferretería Ruiz|       3|  149.5|2026-11-02|
| PED-5002|    Bodegas Sol|      12| 1320.0|2026-11-03|
| PED-5003| Talleres Norte|       1|   89.9|2026-11-03|
+---------+---------------+--------+-------+----------+
```

---

**Highlights:**

34. Los objetos `date` de Python se convierten en columnas de tipo `date` de Spark. Si las fechas fueran textos como `"2026-11-02"`, Spark las inferiría como `string`.
35. Con `StructType` se controla todo: nombre, tipo y si admite nulos. Cada `StructField` recibe esos tres datos, y los tipos se escriben con paréntesis porque son objetos: `StringType()`.
36. El texto DDL produce exactamente el mismo esquema en una sola línea. `NOT NULL` equivale a `nullable=False`. Es la forma más habitual de escribir esquemas en el día a día.
37. Con un esquema explícito, Spark **comprueba** los datos al crear el DataFrame: un `None` en `id_pedido` o un texto en `unidades` provocarían un error.
---

### Ejemplo 3.3 · Opciones de `show()` y valores nulos

> El equipo de atención al cliente de un e-commerce revisa las incidencias abiertas. Algunas no tienen prioridad o equipo asignado. Se muestran de tres formas para ver cómo controlar `show()`.

```python
incidencias = [
    ("INC-901", "Pago duplicado en la pasarela de tarjetas del cliente", "alta", None),
    ("INC-902", "Retraso en el envío", "media", "Logística"),
    ("INC-903", "No llega el email de confirmación del pedido realizado", None, "Sistemas"),
    ("INC-904", "Producto dañado", "alta", "Calidad"),
]
df = spark.createDataFrame(incidencias, "id STRING, descripcion STRING, prioridad STRING, equipo STRING")

print("1) show() por defecto")
df.show()

print("2) Solo 2 filas y sin recortar el texto")
df.show(2, truncate=False)

print("3) Formato vertical, recortando a 25 caracteres")
df.show(1, truncate=25, vertical=True)
```

**Salida esperada:**

```plain text
1) show() por defecto
+-------+--------------------+---------+---------+
|     id|         descripcion|prioridad|   equipo|
+-------+--------------------+---------+---------+
|INC-901|Pago duplicado en...|     alta|     NULL|
|INC-902| Retraso en el envío|    media|Logística|
|INC-903|No llega el email...|     NULL| Sistemas|
|INC-904|     Producto dañado|     alta|  Calidad|
+-------+--------------------+---------+---------+

2) Solo 2 filas y sin recortar el texto
+-------+-----------------------------------------------------+---------+---------+
|id     |descripcion                                          |prioridad|equipo   |
+-------+-----------------------------------------------------+---------+---------+
|INC-901|Pago duplicado en la pasarela de tarjetas del cliente|alta     |NULL     |
|INC-902|Retraso en el envío                                  |media    |Logística|
+-------+-----------------------------------------------------+---------+---------+
only showing top 2 rows

3) Formato vertical, recortando a 25 caracteres
-RECORD 0--------------------------------
 id          | INC-901
 descripcion | Pago duplicado en la p...
 prioridad   | alta
 equipo      | NULL
only showing top 1 row
```

---

**Highlights:**

38. Los `None` de Python aparecen como **`NULL`**: es la forma en que Spark representa un valor ausente.
39. `show()` muestra por defecto **20 filas**. Cuando hay más filas que las mostradas, añade el aviso `only showing top N rows`.
40. Con `truncate=False` los textos no se recortan y se alinean a la izquierda. Con un número (`truncate=25`) se recorta a esa longitud.
41. `vertical=True` muestra cada fila como un bloque de pares columna-valor. Es muy útil cuando el DataFrame tiene muchas columnas.
42. En Databricks, `display(df)` no recorta los textos y en la tabla interactiva se pueden ensanchar las columnas. En Jupyter, la tabla HTML de `display(df)` recorta los textos a 20 caracteres, igual que `show()`.
---

## Sección 4. Leer ficheros

### Definición

> En la práctica, los DataFrames casi nunca se crean a mano: se **leen** de ficheros, bases de datos o servicios en la nube. Spark lo hace con el objeto **`DataFrameReader`**, al que se accede con `spark.read`.

**Dónde se guardan los ficheros en cada entorno**

> Spark lee ficheros a partir de una **ruta**. Lo que cambia entre entornos es **dónde** está esa ruta. La celda de configuración (Sección 0) guarda la carpeta de la clase en la variable `RUTA`, así que los ejemplos son iguales en los tres:

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-010.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-011.png)

---

**Formatos más habituales**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-012.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-013.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-014.png)

---

### Sintaxis

```python
# RUTA la define la celda de configuración (Sección 0)

# Forma con argumentos
df = spark.read.csv(f"{RUTA}/fichero.csv", header=True, inferSchema=True)

# Forma con .option(), equivalente
df = (
    spark.read
    .option("header", True)
    .option("sep", ";")
    .option("mode", "DROPMALFORMED")
    .schema("col1 STRING, col2 INT")
    .csv(f"{RUTA}/fichero.csv")
)

df = spark.read.json(f"{RUTA}/fichero.json")
df.select("columna_struct.campo")        # acceder a un campo anidado
```

> La ruta puede ser un fichero, una **carpeta** (se leen todos los ficheros que contiene) o un patrón como `f"{RUTA}/ventas_*.csv"`.

---

### Ejemplo 4.1 · Ventas de una cadena de tiendas de café

> Una cadena de tiendas de café recibe cada día un CSV con las ventas de sus locales. Se lee el fichero de tres formas para ver qué aporta cada opción. El propio código crea primero el fichero en el volumen.

```python
from pathlib import Path

# 0. Preparar el fichero de datos en RUTA (en un proyecto real ya existiría)
Path(f"{RUTA}/ventas_tiendas.csv").write_text(
    "fecha,tienda,producto,unidades,precio_unitario\n"
    "2026-11-02,Madrid Centro,Cafetera espresso,2,149.90\n"
    "2026-11-02,Valencia Puerto,Molinillo eléctrico,5,39.50\n"
    "2026-11-03,Madrid Centro,Café en grano 1 kg,12,18.75\n"
    "2026-11-03,Sevilla Triana,Cafetera espresso,1,149.90\n",
    encoding="utf-8",
)

# 1. Sin opciones
sin_opciones = spark.read.csv(f"{RUTA}/ventas_tiendas.csv")
print("--- Sin opciones ---")
sin_opciones.printSchema()
sin_opciones.show(2)

# 2. Con cabecera
con_cabecera = spark.read.csv(f"{RUTA}/ventas_tiendas.csv", header=True)
print("--- header=True ---")
con_cabecera.printSchema()

# 3. Con cabecera e inferencia de tipos
ventas = spark.read.csv(f"{RUTA}/ventas_tiendas.csv", header=True, inferSchema=True)
print("--- header=True, inferSchema=True ---")
ventas.printSchema()
ventas.show()
```

**Salida esperada:**

```plain text
--- Sin opciones ---
root
 |-- _c0: string (nullable = true)
 |-- _c1: string (nullable = true)
 |-- _c2: string (nullable = true)
 |-- _c3: string (nullable = true)
 |-- _c4: string (nullable = true)

+----------+-------------+-----------------+--------+---------------+
|       _c0|          _c1|              _c2|     _c3|            _c4|
+----------+-------------+-----------------+--------+---------------+
|     fecha|       tienda|         producto|unidades|precio_unitario|
|2026-11-02|Madrid Centro|Cafetera espresso|       2|         149.90|
+----------+-------------+-----------------+--------+---------------+
only showing top 2 rows

--- header=True ---
root
 |-- fecha: string (nullable = true)
 |-- tienda: string (nullable = true)
 |-- producto: string (nullable = true)
 |-- unidades: string (nullable = true)
 |-- precio_unitario: string (nullable = true)

--- header=True, inferSchema=True ---
root
 |-- fecha: date (nullable = true)
 |-- tienda: string (nullable = true)
 |-- producto: string (nullable = true)
 |-- unidades: integer (nullable = true)
 |-- precio_unitario: double (nullable = true)

+----------+---------------+-------------------+--------+---------------+
|     fecha|         tienda|           producto|unidades|precio_unitario|
+----------+---------------+-------------------+--------+---------------+
|2026-11-02|  Madrid Centro|  Cafetera espresso|       2|          149.9|
|2026-11-02|Valencia Puerto|Molinillo eléctrico|       5|           39.5|
|2026-11-03|  Madrid Centro| Café en grano 1 kg|      12|          18.75|
|2026-11-03| Sevilla Triana|  Cafetera espresso|       1|          149.9|
+----------+---------------+-------------------+--------+---------------+
```

---

**Highlights:**

43. **Sin opciones**, Spark no sabe que la primera línea es una cabecera: llama a las columnas `_c0`, `_c1`… y trata la cabecera como **una fila más** de datos.
44. Con `header=True` las columnas tienen nombre, pero **todas son ****`string`**: un CSV es texto y Spark no convierte nada si no se le pide. Con texto no se puede sumar ni comparar importes.
45. Con `inferSchema=True`, Spark detecta la fecha, el entero y el decimal. Al leer ficheros, a diferencia de `createDataFrame()`, infiere los enteros como `integer`.
46. Fíjate en `149.90`: como texto se muestra tal cual; como `double` se muestra `149.9`. Es el mismo número.
47. `f"{RUTA}/ventas_tiendas.csv"` es un **f-string**: guardar la carpeta de datos en una variable evita repetirla y es lo que permite que **el mismo código** funcione en los tres entornos.
48. Tras ejecutar la celda, el fichero aparece en la carpeta de datos de tu entorno: en Databricks, en **Catalog** → `workspace` → `default` → `clase_26`; en local, en `C:\SparkLocal\workspace\datos\clase_26`; en Docker, en `C:\cursos\spark-cluster\datos\clase_26`.
---

### Ejemplo 4.2 · Lecturas de contadores con esquema y registros erróneos

> Una comercializadora eléctrica recibe las lecturas mensuales de sus contadores en un fichero separado por **punto y coma**. Algunos contadores envían datos erróneos: una lectura con el texto `error_lectura` y una fecha con formato distinto. Se lee con un **esquema explícito** y se comparan los tres modos de tratar los registros incorrectos.

```python
from pathlib import Path

Path(f"{RUTA}/lecturas_contadores.csv").write_text(
    "id_contador;fecha;consumo_kwh;tarifa\n"
    "CNT-0001;2026-10-31;312.4;2.0TD\n"
    "CNT-0002;2026-10-31;error_lectura;2.0TD\n"
    "CNT-0003;2026-10-31;1840.0;3.0TD\n"
    "CNT-0004;31/10/2026;275.9;2.0TD\n"
    "CNT-0005;2026-10-31;98.2;2.0TD\n",
    encoding="utf-8",
)

esquema = "id_contador STRING, fecha DATE, consumo_kwh DOUBLE, tarifa STRING"

# 1. PERMISSIVE (por defecto): los valores que no encajan se convierten en NULL
permisivo = (
    spark.read
    .option("header", True)
    .option("sep", ";")
    .schema(esquema)
    .csv(f"{RUTA}/lecturas_contadores.csv")
)
print("--- mode = PERMISSIVE ---")
permisivo.printSchema()
permisivo.show()

# 2. DROPMALFORMED: descarta las filas que no encajan con el esquema
descartando = (
    spark.read
    .option("header", True)
    .option("sep", ";")
    .option("mode", "DROPMALFORMED")
    .schema(esquema)
    .csv(f"{RUTA}/lecturas_contadores.csv")
)
print("--- mode = DROPMALFORMED ---")
descartando.show()

# 3. FAILFAST: se detiene en la primera fila incorrecta
estricto = (
    spark.read
    .option("header", True)
    .option("sep", ";")
    .option("mode", "FAILFAST")
    .schema(esquema)
    .csv(f"{RUTA}/lecturas_contadores.csv")
)
print("--- mode = FAILFAST ---")
try:
    estricto.show()
except Exception:
    print("Lectura cancelada: hay registros que no cumplen el esquema")
```

**Salida esperada:**

```plain text
--- mode = PERMISSIVE ---
root
 |-- id_contador: string (nullable = true)
 |-- fecha: date (nullable = true)
 |-- consumo_kwh: double (nullable = true)
 |-- tarifa: string (nullable = true)

+-----------+----------+-----------+------+
|id_contador|     fecha|consumo_kwh|tarifa|
+-----------+----------+-----------+------+
|   CNT-0001|2026-10-31|      312.4| 2.0TD|
|   CNT-0002|2026-10-31|       NULL| 2.0TD|
|   CNT-0003|2026-10-31|     1840.0| 3.0TD|
|   CNT-0004|      NULL|      275.9| 2.0TD|
|   CNT-0005|2026-10-31|       98.2| 2.0TD|
+-----------+----------+-----------+------+

--- mode = DROPMALFORMED ---
+-----------+----------+-----------+------+
|id_contador|     fecha|consumo_kwh|tarifa|
+-----------+----------+-----------+------+
|   CNT-0001|2026-10-31|      312.4| 2.0TD|
|   CNT-0003|2026-10-31|     1840.0| 3.0TD|
|   CNT-0005|2026-10-31|       98.2| 2.0TD|
+-----------+----------+-----------+------+

--- mode = FAILFAST ---
Lectura cancelada: hay registros que no cumplen el esquema
```

---

**Highlights:**

49. Con `.schema()`, Spark **no recorre** el fichero para deducir tipos: lee una sola vez. Es la forma recomendada en pipelines.
50. El esquema se ha escrito como texto DDL. También se podría pasar un `StructType`.
51. **PERMISSIVE** conserva las 5 filas, pero pierde información sin avisar: `error_lectura` y `31/10/2026` se han convertido en `NULL`. Habrá que detectar esos nulos después.
52. **DROPMALFORMED** descarta las 2 filas incorrectas. Es cómodo, pero también **silencioso**: en un sistema real conviene contar cuántas filas se han perdido.
53. **FAILFAST** es la opción para datos que **deben** ser correctos (por ejemplo, la facturación): mejor parar el proceso que facturar con datos incompletos.
54. Si se quita el `try / except`, la celda termina con un error largo. El motivo aparece en el mensaje con el código `MALFORMED_RECORD_IN_PARSING` y la fila que lo ha provocado. En local y en Docker, el tipo de la excepción es `Py4JJavaError` (el error viene de la JVM a través de Py4J); en Databricks, una excepción de Spark Connect. Por eso se captura con `except Exception`, que sirve en los tres.
55. En local y en Docker es normal que, **aunque el error se capture**, aparezca un bloque de log en rojo en la salida de la celda o en la terminal. Lo escribe Spark al cancelar la tarea; el código ha funcionado como se esperaba.
---

### Ejemplo 4.3 · Telemetría de camiones en JSON con campos anidados

> Una empresa de transporte recibe la telemetría de sus camiones en formato **JSON Lines**: un objeto JSON por línea. Cada objeto incluye un objeto anidado `ubicacion` y una lista de `alertas`. Se lee el fichero y se accede a los campos anidados.

```python
from pathlib import Path

Path(f"{RUTA}/telemetria_camiones.json").write_text(
    '{"camion": "TRK-11", "velocidad_kmh": 87.5, "ubicacion": {"ciudad": "Zaragoza", "lat": 41.65, "lon": -0.88}, "alertas": ["neumatico"]}\n'
    '{"camion": "TRK-12", "velocidad_kmh": 0.0, "ubicacion": {"ciudad": "Bilbao", "lat": 43.26, "lon": -2.93}, "alertas": []}\n'
    '{"camion": "TRK-13", "velocidad_kmh": 104.2, "ubicacion": {"ciudad": "Madrid", "lat": 40.42, "lon": -3.70}, "alertas": ["velocidad", "combustible"]}\n',
    encoding="utf-8",
)

telemetria = spark.read.json(f"{RUTA}/telemetria_camiones.json")
telemetria.printSchema()
telemetria.show(truncate=False)

print("--- Campos del struct anidado ---")
telemetria.select("camion", "ubicacion.ciudad", "ubicacion.lat").show()
```

**Salida esperada:**

```plain text
root
 |-- alertas: array (nullable = true)
 |    |-- element: string (containsNull = true)
 |-- camion: string (nullable = true)
 |-- ubicacion: struct (nullable = true)
 |    |-- ciudad: string (nullable = true)
 |    |-- lat: double (nullable = true)
 |    |-- lon: double (nullable = true)
 |-- velocidad_kmh: double (nullable = true)

+------------------------+------+------------------------+-------------+
|alertas                 |camion|ubicacion               |velocidad_kmh|
+------------------------+------+------------------------+-------------+
|[neumatico]             |TRK-11|{Zaragoza, 41.65, -0.88}|87.5         |
|[]                      |TRK-12|{Bilbao, 43.26, -2.93}  |0.0          |
|[velocidad, combustible]|TRK-13|{Madrid, 40.42, -3.7}   |104.2        |
+------------------------+------+------------------------+-------------+

--- Campos del struct anidado ---
+------+--------+-----+
|camion|  ciudad|  lat|
+------+--------+-----+
|TRK-11|Zaragoza|41.65|
|TRK-12|  Bilbao|43.26|
|TRK-13|  Madrid|40.42|
+------+--------+-----+
```

---

**Highlights:**

56. El JSON **sí** trae tipos (números, textos, listas, objetos), así que Spark infiere el esquema sin necesidad de `inferSchema`.
57. Al inferir un JSON, Spark ordena las columnas **alfabéticamente**: `alertas` aparece antes que `camion`.
58. El objeto anidado se convierte en una columna de tipo **`struct`** y la lista, en una de tipo **`array`**. Es como una tupla y una lista de Python **dentro** de una celda.
59. A los campos de un `struct` se accede con un **punto**: `"ubicacion.ciudad"`. La columna resultante se llama solo `ciudad`.
60. Cada línea del fichero debe contener un objeto JSON **completo**. Si el JSON ocupa varias líneas (por ejemplo, un JSON con sangría), hay que añadir `multiLine=True`.
61. En Databricks, con `display(telemetria)`, las columnas `struct` y `array` se pueden desplegar en la tabla interactiva. En Jupyter, la tabla HTML las muestra como texto, igual que `show()`.
---

## Sección 5. Transformaciones, acciones y evaluación perezosa

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-015.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-016.png)

---

**Dos tipos de error**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-017.png)

---

### Sintaxis

```python
df2 = df.filter(...)          # transformación: no se ejecuta nada
df3 = df2.withColumn(...)     # transformación: no se ejecuta nada
df3.columns                   # se analiza el plan, pero no se procesan datos
df3.count()                   # acción: se ejecuta todo el plan

df3.explain()                 # muestra el plan físico que se ejecutaría
```

---

### Ejemplo 5.1 · Medir la pereza

> Una plataforma de publicidad digital registra 50 millones de clics. Se encadenan tres transformaciones y se mide cuánto tardan. Después se ejecuta una acción y se mide de nuevo.

```python
import time

from pyspark.sql import functions as F

clics = spark.range(0, 50_000_000).withColumnRenamed("id", "id_clic")

inicio = time.perf_counter()
pares = clics.filter(F.col("id_clic") % 2 == 0)                        # transformación
con_importe = pares.withColumn("importe", F.col("id_clic") * 0.01)     # transformación
grandes = con_importe.filter(F.col("importe") > 400_000)               # transformación
t_transformaciones = time.perf_counter() - inicio

print("Tipo de 'grandes':", type(grandes).__name__)
print("¿Las transformaciones tardaron menos de 1 segundo?", t_transformaciones < 1)

inicio = time.perf_counter()
total = grandes.count()                                                # acción
t_accion = time.perf_counter() - inicio

print("Filas que cumplen el filtro:", total)
print("¿La acción tardó más que las transformaciones?", t_accion > t_transformaciones)
```

**Salida esperada:**

```plain text
Tipo de 'grandes': DataFrame
¿Las transformaciones tardaron menos de 1 segundo? True
Filas que cumplen el filtro: 4999999
¿La acción tardó más que las transformaciones? True
```

---

**Highlights:**

62. Las tres transformaciones sobre 50 millones de filas tardan **milisegundos**: no se ha procesado ninguna fila. Solo se ha construido un plan, y `grandes` es un `DataFrame` que **describe** el resultado.
63. El trabajo real ocurre en `count()`, que es una acción. En Serverless, además, es el momento en que el plan viaja al servidor de Spark. En local y en Docker, cada transformación se analiza al escribirla, pero analizar un plan tampoco procesa datos: sigue tardando milisegundos.
64. Se imprimen comparaciones en lugar de tiempos porque los tiempos exactos dependen del entorno: de la CPU del portátil, del número de executors del clúster Docker o del cómputo que asigne Databricks.
65. Comprobación: `importe > 400 000` equivale a `id_clic > 40 000 000`. Los pares entre 40 000 002 y 49 999 998 son 4 999 999.
66. `time.perf_counter()` (biblioteca estándar) mide intervalos de tiempo con precisión.
67. Si cada transformación se ejecutara al escribirla, habría que recorrer los datos tres veces. Al ejecutarlas juntas, Spark lo hace **en una sola pasada**.
---

### Ejemplo 5.2 - Errores de análisis frente a errores de datos

> El departamento financiero de una empresa importa facturas cuyo importe llega como texto. Una de ellas tiene el importe escrito en letra. Se provocan los dos tipos de error para ver **cuándo** aparece cada uno en tu entorno, y después se usa una conversión tolerante.

```python
from pyspark.sql import functions as F

facturas = spark.createDataFrame(
    [("FAC-01", "1200"), ("FAC-02", "980"), ("FAC-03", "mil quinientos")],
    "factura STRING, importe_texto STRING",
)

# 1. Error de ANÁLISIS: la columna no existe
try:
    mal_escrita = facturas.select("importe_total")       # PySpark clásico falla AQUÍ
    print("1) select() definido sin errores")
    mal_escrita.columns                                  # Spark Connect falla AQUÍ
except Exception as error:
    print("2) Error de análisis:", type(error).__name__)

# 2. Error de DATOS: la conversión es válida, pero un valor no se puede convertir
convertidas = facturas.withColumn("importe", F.col("importe_texto").cast("int"))
print("3) Columnas de 'convertidas':", convertidas.columns)

try:
    convertidas.show()                                   # aquí se procesan los datos
except Exception:
    print("4) Falla al ejecutar la acción show()")

# 3. Conversión tolerante: try_cast devuelve NULL en lugar de fallar
facturas.withColumn("importe", F.col("importe_texto").try_cast("int")).show()
```

**Salida esperada en local y en Docker** (PySpark clásico):

```plain text
2) Error de análisis: AnalysisException
3) Columnas de 'convertidas': ['factura', 'importe_texto', 'importe']
4) Falla al ejecutar la acción show()
+-------+--------------+-------+
|factura| importe_texto|importe|
+-------+--------------+-------+
| FAC-01|          1200|   1200|
| FAC-02|           980|    980|
| FAC-03|mil quinientos|   NULL|
+-------+--------------+-------+
```

**Salida esperada en Databricks Serverless** (Spark Connect): igual, pero con una línea más al principio:

```plain text
1) select() definido sin errores
2) Error de análisis: AnalysisException
...
```

---

**Highlights:**

68. **Dónde salta el error de análisis.** En PySpark clásico (local y Docker), `facturas.select("importe_total")` falla **en esa misma línea**: Spark analiza el plan nada más escribir la transformación y no llega a imprimir el paso 1. En Serverless, el `select()` se acepta porque el plan todavía no se ha enviado a Spark, y el error aparece al pedir `columns`, cuando Spark tiene que **analizar** el plan para saber qué columnas tendrá el resultado.
69. Por eso el `select()` está **dentro** del `try`: así la celda funciona en los tres entornos y muestra en cuál de los dos momentos falla.
70. En los dos modos la excepción es `AnalysisException`, con el código `UNRESOLVED_COLUMN` y una sugerencia de las columnas que sí existen. Y en los dos, **no se ha procesado ningún dato**.
71. `cast("int")` es una transformación **válida**: el plan es correcto y `convertidas.columns` funciona sin problema en cualquier entorno.
72. El valor `"mil quinientos"` solo se lee al ejecutar `show()`, y es entonces cuando aparece el error, con el código `CAST_INVALID_INPUT`. Esto es igual en los tres entornos. En un pipeline real, un error de datos puede aparecer **horas después** de haber escrito el código.
73. `try_cast()` devuelve `NULL` cuando un valor no se puede convertir, en lugar de detener el proceso. Es el mismo comportamiento que el modo `PERMISSIVE` de la Sección 4.
74. En Spark 4 (local, Docker y Databricks Serverless) las conversiones son **estrictas** por defecto (modo ANSI). En versiones anteriores de Spark, `cast()` devolvía `NULL` sin avisar.
75. En local y en Docker, aunque los errores se capturen, Spark puede escribir bloques de log en rojo. No indican un fallo de la celda.
76. Buena práctica derivada: tras definir una transformación compleja, `printSchema()` o `columns` permiten detectar los errores de análisis **sin** procesar datos, en cualquier entorno.
---

### Ejemplo 5.3 - El plan de ejecución con `explain()`

> Una empresa de paquetería recibe sus envíos en un CSV y quiere calcular la tarifa con IVA de los envíos a Madrid de más de 1 kg. El código encadena dos filtros con un cálculo en medio. Con `explain()` se comprueba cómo reorganiza Spark los pasos antes de ejecutarlos.

```python
from pathlib import Path

from pyspark.sql import functions as F

Path(f"{RUTA}/envios.csv").write_text(
    "envio,destino,peso_kg,tarifa\n"
    "ENV-1,Madrid,2.5,4.90\n"
    "ENV-2,Bilbao,12.0,9.50\n"
    "ENV-3,Madrid,31.0,18.00\n"
    "ENV-4,Sevilla,0.8,3.90\n",
    encoding="utf-8",
)

envios = spark.read.csv(
    f"{RUTA}/envios.csv",
    header=True,
    schema="envio STRING, destino STRING, peso_kg DOUBLE, tarifa DOUBLE",
)

resultado = (
    envios
    .filter(F.col("destino") == "Madrid")
    .withColumn("tarifa_con_iva", F.round(F.col("tarifa") * 1.21, 2))
    .filter(F.col("peso_kg") > 1)
    .select("envio", "tarifa_con_iva")
)

resultado.explain()
resultado.show()
```

**Salida esperada** de `show()` (igual en los tres entornos):

```plain text
+-----+--------------+
|envio|tarifa_con_iva|
+-----+--------------+
|ENV-1|          5.93|
|ENV-3|         21.78|
+-----+--------------+
```

**Salida de ****`explain()`**** en local y en Docker** (los números tras `#` y la ruta cambian):

```plain text
== Physical Plan ==
*(1) Project [envio#41, round((tarifa#44 * 1.21), 2) AS tarifa_con_iva#46]
+- *(1) Filter (((isnotnull(destino#42) AND isnotnull(peso_kg#43)) AND (destino#42 = Madrid)) AND (peso_kg#43 > 1.0))
   +- FileScan csv [envio#41,destino#42,peso_kg#43,tarifa#44] Batched: false, DataFilters: [...], Format: CSV, Location: InMemoryFileIndex(1 paths)[file:/opt/datos/clase_26/envios.csv], PartitionFilters: [], PushedFilters: [IsNotNull(destino), IsNotNull(peso_kg), EqualTo(destino,Madrid), GreaterThan(peso_kg,1.0)], ReadSchema: struct<envio:string,destino:string,peso_kg:double,tarifa:double>
```

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-018.png)

---

**Highlights:**

77. El plan se lee **de abajo arriba**: primero se leen los datos, después se filtra y por último se calculan y eligen las columnas (`Project`).
78. En el código hay **dos** `filter()` separados por un `withColumn()`. En el plan hay **un solo** filtro que combina las dos condiciones, y se aplica **antes** de calcular el IVA. Catalyst ha reorganizado el trabajo para calcular el IVA solo de las filas que pasan los filtros.
79. Catalyst añade por su cuenta `isnotnull(...)`: una fila con destino o peso nulo nunca puede cumplir las condiciones.
80. `PushedFilters` indica que los filtros se han **empujado** hasta el lector del CSV, que puede descartar filas mientras lee. Con formatos como Parquet, esto evita incluso leer partes enteras del fichero.
81. El `withColumn()` y el `select()` se fusionan en un solo `Project`.
82. `(1)` indica que esas operaciones se han compilado juntas en un único bloque de código (*whole-stage code generation*) dentro del stage 1.
83. Los datos se leen de un fichero en lugar de crearse con `createDataFrame()`: con datos creados en el propio notebook, el plan cambia según el entorno (en algunos casos Spark lo resuelve entero en el driver), y no se vería el filtro con claridad.
84. Los números después de `#` (`destino#42`) son identificadores internos de las columnas. Varían entre ejecuciones.
85. Gracias al optimizador, el orden en que se escriben las transformaciones importa poco para el rendimiento. Lo importante es escribir código **claro**.
---

## Sección 6. Trabajar con columnas

### Definición

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-019.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-020.png)

---

**Cuatro formas de referirse a una columna**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-021.png)

---

### Sintaxis

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

df.select("a", col("b"), (col("c") * 2).alias("c_doble"))
df.withColumn("nueva", col("a") + col("b"))
df.withColumn("a", col("a").cast("int"))        # sustituye la columna a
df.withColumnRenamed("a", "a_nuevo")
df.drop("a", "b")

F.when(cond1, valor1).when(cond2, valor2).otherwise(valor_por_defecto)
```

---

### Ejemplo 6.1 · Seleccionar columnas de la plantilla

> El departamento de recursos humanos de una consultora necesita varios listados de la plantilla. Se seleccionan columnas por nombre, con las cuatro formas de referirse a una columna y con expresiones calculadas a las que se da un alias.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

empleados = spark.createDataFrame(
    [("E-01", "Laura Gómez", "Finanzas", 42000.0, "Madrid"),
     ("E-02", "Iván Torres", "Ventas", 31000.0, "Valencia"),
     ("E-03", "Nuria Sanz", "Tecnología", 51000.0, "Madrid")],
    "id STRING, nombre STRING, departamento STRING, salario_anual DOUBLE, sede STRING",
)

# 1. Seleccionar por nombre de columna (texto)
empleados.select("nombre", "departamento").show()

# 2. Las cuatro formas de referirse a una columna
empleados.select(
    "nombre",                        # texto
    col("sede"),                     # función col()
    empleados.departamento,          # atributo del DataFrame
    empleados["salario_anual"],      # índice del DataFrame
).show()

# 3. Expresiones y alias
empleados.select(
    col("nombre").alias("empleado"),
    F.round(col("salario_anual") / 14, 2).alias("salario_mensual_14_pagas"),
    F.upper(col("sede")).alias("sede_mayus"),
).show()
```

**Salida esperada:**

```plain text
+-----------+------------+
|     nombre|departamento|
+-----------+------------+
|Laura Gómez|    Finanzas|
|Iván Torres|      Ventas|
| Nuria Sanz|  Tecnología|
+-----------+------------+

+-----------+--------+------------+-------------+
|     nombre|    sede|departamento|salario_anual|
+-----------+--------+------------+-------------+
|Laura Gómez|  Madrid|    Finanzas|      42000.0|
|Iván Torres|Valencia|      Ventas|      31000.0|
| Nuria Sanz|  Madrid|  Tecnología|      51000.0|
+-----------+--------+------------+-------------+

+-----------+------------------------+----------+
|   empleado|salario_mensual_14_pagas|sede_mayus|
+-----------+------------------------+----------+
|Laura Gómez|                  3000.0|    MADRID|
|Iván Torres|                 2214.29|  VALENCIA|
| Nuria Sanz|                 3642.86|    MADRID|
+-----------+------------------------+----------+
```

---

**Highlights:**

86. `select()` devuelve un DataFrame **solo** con las columnas indicadas y en el orden indicado.
87. Las cuatro formas del paso 2 dan el mismo resultado. En el resto de la clase se usa sobre todo `col()`, que funciona en cualquier contexto.
88. Sin `.alias()`, la columna calculada se llamaría `round((salario_anual / 14), 2)`. Dar nombre a las expresiones es imprescindible para poder usarlas después.
89. `from pyspark.sql.functions import col` permite escribir `col("x")` en lugar de `F.col("x")`. Ambos imports son compatibles.
90. `F.upper()` recibe una columna y devuelve otra columna: no transforma un texto, sino **todas** las filas de la columna.
---

### Ejemplo 6.2 · Calcular las líneas de factura de una tienda deportiva

> Una tienda online de material deportivo calcula sus facturas a partir de las líneas de pedido. Cada línea tiene unidades, precio y un porcentaje de descuento. Se encadenan varias columnas calculadas: bruto, descuento, base imponible, IVA y total; se añade la moneda, se renombra una columna y se eliminan las auxiliares.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

lineas = spark.createDataFrame(
    [("PED-1", "Zapatillas trail", 2, 89.90, 0.10),
     ("PED-1", "Calcetines técnicos", 3, 12.50, 0.00),
     ("PED-2", "Mochila 30 L", 1, 64.00, 0.15)],
    "pedido STRING, producto STRING, uds INT, precio DOUBLE, dto DOUBLE",
)

facturado = (
    lineas
    .withColumn("bruto", col("uds") * col("precio"))
    .withColumn("descuento", F.round(col("bruto") * col("dto"), 2))
    .withColumn("base", F.round(col("bruto") - col("descuento"), 2))
    .withColumn("iva", F.round(col("base") * 0.21, 2))
    .withColumn("total", F.round(col("base") + col("iva"), 2))
    .withColumn("moneda", F.lit("EUR"))
    .withColumnRenamed("uds", "unidades")
    .drop("dto", "bruto")
)

facturado.show()
print("Columnas de 'lineas' (original):", lineas.columns)
print("Columnas de 'facturado':", facturado.columns)
```

**Salida esperada:**

```plain text
+------+-------------------+--------+------+---------+------+-----+-----+------+
|pedido|           producto|unidades|precio|descuento|  base|  iva|total|moneda|
+------+-------------------+--------+------+---------+------+-----+-----+------+
| PED-1|   Zapatillas trail|       2|  89.9|    17.98|161.82|33.98|195.8|   EUR|
| PED-1|Calcetines técnicos|       3|  12.5|      0.0|  37.5| 7.88|45.38|   EUR|
| PED-2|       Mochila 30 L|       1|  64.0|      9.6|  54.4|11.42|65.82|   EUR|
+------+-------------------+--------+------+---------+------+-----+-----+------+

Columnas de 'lineas' (original): ['pedido', 'producto', 'uds', 'precio', 'dto']
Columnas de 'facturado': ['pedido', 'producto', 'unidades', 'precio', 'descuento', 'base', 'iva', 'total', 'moneda']
```

---

**Highlights:**

91. Cada `withColumn()` puede usar las columnas creadas en los pasos anteriores: `descuento` usa `bruto`, `base` usa `bruto` y `descuento`…
92. Cálculo de la primera línea: bruto 2 × 89,90 = 179,80 € → descuento del 10 % = 17,98 € → base 161,82 € → IVA 33,98 € → total 195,80 €.
93. `F.lit("EUR")` crea una columna con el **mismo valor** en todas las filas. Sin `lit()`, Spark interpretaría `"EUR"` como el **nombre** de una columna.
94. La columna `bruto` se usa en los cálculos y después se elimina con `drop()`. Las columnas auxiliares no tienen por qué llegar al resultado final.
95. `lineas` **no ha cambiado**: sigue teniendo sus 5 columnas originales. `facturado` es un DataFrame nuevo.
96. Encadenar muchos `withColumn()` es cómodo y legible para unos pocos cálculos. Con decenas de columnas nuevas, es más eficiente un solo `select()` con todas las expresiones.
---

### Ejemplo 6.3 · Segmentar clientes con `when()` y convertir tipos

> Una distribuidora de bebidas quiere segmentar a sus clientes por facturación anual: **Premium** desde 10 000 €, **Estándar** desde 3 000 € y **Básico** el resto. Además, quiere marcar como fidelizados a los clientes con 5 años o más de antigüedad. La antigüedad llega como texto desde el CRM y hay que convertirla a entero.

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import col

clientes = spark.createDataFrame(
    [("C-100", "Bodegas Sol", 18500.0, "12"),
     ("C-101", "Talleres Norte", 4200.0, "3"),
     ("C-102", "Ferretería Ruiz", 950.0, "1"),
     ("C-103", "Hostelería Levante", 7600.0, "9")],
    "id STRING, cliente STRING, facturacion_anual DOUBLE, antiguedad_anios STRING",
)

segmentados = (
    clientes
    .withColumn("antiguedad_anios", col("antiguedad_anios").cast("int"))
    .withColumn(
        "segmento",
        F.when(col("facturacion_anual") >= 10000, "Premium")
         .when(col("facturacion_anual") >= 3000, "Estándar")
         .otherwise("Básico"),
    )
    .withColumn("fidelizado", col("antiguedad_anios") >= 5)
)

segmentados.printSchema()
segmentados.show()
```

**Salida esperada:**

```plain text
root
 |-- id: string (nullable = true)
 |-- cliente: string (nullable = true)
 |-- facturacion_anual: double (nullable = true)
 |-- antiguedad_anios: integer (nullable = true)
 |-- segmento: string (nullable = false)
 |-- fidelizado: boolean (nullable = true)

+-----+------------------+-----------------+----------------+--------+----------+
|   id|           cliente|facturacion_anual|antiguedad_anios|segmento|fidelizado|
+-----+------------------+-----------------+----------------+--------+----------+
|C-100|       Bodegas Sol|          18500.0|              12| Premium|      true|
|C-101|    Talleres Norte|           4200.0|               3|Estándar|     false|
|C-102|   Ferretería Ruiz|            950.0|               1|  Básico|     false|
|C-103|Hostelería Levante|           7600.0|               9|Estándar|      true|
+-----+------------------+-----------------+----------------+--------+----------+
```

---

**Highlights:**

97. `withColumn("antiguedad_anios", ...)` usa un nombre que **ya existe**, así que **sustituye** la columna: pasa de `string` a `integer` sin cambiar de posición.
98. `F.when()` se evalúa **en orden**, como un `if / elif / else`: Bodegas Sol cumple las dos primeras condiciones, pero se queda con la primera, `Premium`.
99. Si no se escribe `.otherwise()`, las filas que no cumplen ninguna condición quedan con `NULL`. Con `otherwise()` Spark sabe que nunca habrá nulos, por eso `segmento` aparece como `nullable = false`.
100. Una comparación como `col("antiguedad_anios") >= 5` genera una columna **booleana** (`true` / `false`).
101. La expresión de `F.when()` se reparte en varias líneas con la sangría alineada en los puntos. Al estar dentro de los paréntesis de `withColumn()`, Python lo permite sin `\`.
---

## Sección 7. Filtrar, ordenar y quitar duplicados

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-022.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-023.png)

---

**Los nulos en las comparaciones**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-024.png)

---

### Sintaxis

```python
from pyspark.sql.functions import col

df.filter(col("a") > 10)
df.where((col("a") > 10) & (col("b") == "x"))
df.filter((col("a") > 10) | ~(col("b") == "x"))
df.filter(col("c").isin(["v1", "v2"]))
df.filter(col("d").between(1, 5))
df.filter(col("e").isNull())

df.orderBy("a")                               # ascendente
df.orderBy(col("a").desc(), col("b").asc())   # varias columnas
df.limit(5)
df.distinct()
df.dropDuplicates(["a", "b"])
```

---

### Ejemplo 7.1 · Detectar transferencias sospechosas

> El equipo de prevención del fraude de un banco revisa las transferencias del día. Se aplican filtros con una condición, con varias condiciones combinadas, con listas de valores, con negaciones y con rangos.

```python
from pyspark.sql.functions import col

transferencias = spark.createDataFrame(
    [("TR-01", "ES", "DE", 1200.0, "web"),
     ("TR-02", "ES", "ES", 15000.0, "oficina"),
     ("TR-03", "FR", "KY", 9800.0, "app"),
     ("TR-04", "ES", "PA", 450.0, "app"),
     ("TR-05", "IT", "ES", 22000.0, "web"),
     ("TR-06", "ES", "FR", 3100.0, "app")],
    "id STRING, origen STRING, destino STRING, importe DOUBLE, canal STRING",
)

print("1) Importe mayor de 10 000")
transferencias.filter(col("importe") > 10000).show()

print("2) Canal app Y importe mayor de 1 000 (where es un alias de filter)")
transferencias.where((col("canal") == "app") & (col("importe") > 1000)).show()

print("3) Destino en paraísos fiscales O importe mayor de 20 000")
paraisos = ["KY", "PA"]
transferencias.filter(col("destino").isin(paraisos) | (col("importe") > 20000)).show()

print("4) Transferencias internacionales (origen distinto de destino) que NO son de la web")
transferencias.filter((col("origen") != col("destino")) & ~(col("canal") == "web")).show()

print("5) Importe entre 1 000 y 10 000, ambos incluidos")
transferencias.filter(col("importe").between(1000, 10000)).select("id", "importe").show()
```

**Salida esperada:**

```plain text
1) Importe mayor de 10 000
+-----+------+-------+-------+-------+
|   id|origen|destino|importe|  canal|
+-----+------+-------+-------+-------+
|TR-02|    ES|     ES|15000.0|oficina|
|TR-05|    IT|     ES|22000.0|    web|
+-----+------+-------+-------+-------+

2) Canal app Y importe mayor de 1 000 (where es un alias de filter)
+-----+------+-------+-------+-----+
|   id|origen|destino|importe|canal|
+-----+------+-------+-------+-----+
|TR-03|    FR|     KY| 9800.0|  app|
|TR-06|    ES|     FR| 3100.0|  app|
+-----+------+-------+-------+-----+

3) Destino en paraísos fiscales O importe mayor de 20 000
+-----+------+-------+-------+-----+
|   id|origen|destino|importe|canal|
+-----+------+-------+-------+-----+
|TR-03|    FR|     KY| 9800.0|  app|
|TR-04|    ES|     PA|  450.0|  app|
|TR-05|    IT|     ES|22000.0|  web|
+-----+------+-------+-------+-----+

4) Transferencias internacionales (origen distinto de destino) que NO son de la web
+-----+------+-------+-------+-----+
|   id|origen|destino|importe|canal|
+-----+------+-------+-------+-----+
|TR-03|    FR|     KY| 9800.0|  app|
|TR-04|    ES|     PA|  450.0|  app|
|TR-06|    ES|     FR| 3100.0|  app|
+-----+------+-------+-------+-----+

5) Importe entre 1 000 y 10 000, ambos incluidos
+-----+-------+
|   id|importe|
+-----+-------+
|TR-01| 1200.0|
|TR-03| 9800.0|
|TR-06| 3100.0|
+-----+-------+
```

---

**Highlights:**

102. Cada condición combinada va **entre paréntesis**: `(col("canal") == "app") & (col("importe") > 1000)`.
103. `isin(paraisos)` recibe una **lista de Python** y evita escribir `(destino == "KY") | (destino == "PA")`.
104. En el paso 4 se comparan **dos columnas entre sí**: `col("origen") != col("destino")`. TR-02 no aparece porque origen y destino son iguales; TR-05 porque es de la web.
105. `~(col("canal") == "web")` es lo mismo que `col("canal") != "web"`. El operador `~` es útil para negar condiciones complejas.
106. En el paso 5 se encadenan un `filter()` y un `select()`: las transformaciones se combinan libremente.
---

### Ejemplo 7.2 - Leads comerciales con datos incompletos

> El departamento comercial de una empresa de software B2B tiene una lista de *leads* (contactos de posibles clientes) con emails, teléfonos y origen incompletos. Se filtran los nulos correctamente y se comprueban dos trampas habituales.

```python
from pyspark.sql.functions import col

leads = spark.createDataFrame(
    [("L-1", "ana@bodegasol.es", "600111222", "Feria"),
     ("L-2", None, "611222333", "Web"),
     ("L-3", "luis@talleresnorte.es", None, None),
     ("L-4", None, None, "Web")],
    "id STRING, email STRING, telefono STRING, origen STRING",
)

print("1) Leads sin email")
leads.filter(col("email").isNull()).show()

print("2) Leads contactables: email O teléfono")
leads.filter(col("email").isNotNull() | col("telefono").isNotNull()).show()

print("3) ¡Cuidado! Comparar con == None no funciona")
print("   Filas con email == None:", leads.filter(col("email") == None).count())
print("   Filas con email.isNull():", leads.filter(col("email").isNull()).count())

print("4) Un filtro con != también descarta los NULL")
print("   origen != 'Web':", [fila.id for fila in leads.filter(col("origen") != "Web").collect()])
```

**Salida esperada:**

```plain text
1) Leads sin email
+---+-----+---------+------+
| id|email| telefono|origen|
+---+-----+---------+------+
|L-2| NULL|611222333|   Web|
|L-4| NULL|     NULL|   Web|
+---+-----+---------+------+

2) Leads contactables: email O teléfono
+---+--------------------+---------+------+
| id|               email| telefono|origen|
+---+--------------------+---------+------+
|L-1|    ana@bodegasol.es|600111222| Feria|
|L-2|                NULL|611222333|   Web|
|L-3|luis@talleresnort...|     NULL|  NULL|
+---+--------------------+---------+------+

3) ¡Cuidado! Comparar con == None no funciona
   Filas con email == None: 0
   Filas con email.isNull(): 2
4) Un filtro con != también descarta los NULL
   origen != 'Web': ['L-1']
```

---

**Highlights:**

107. `isNull()` e `isNotNull()` son la forma correcta de buscar valores ausentes.
108. `col("email") == None` se traduce a «email = NULL», y cualquier comparación con `NULL` da `NULL`. `filter()` la trata como falsa y **no devuelve ninguna fila**. El código no falla: simplemente da un resultado incorrecto, que es peor.
109. En el paso 4, L-3 tiene `origen` nulo. Intuitivamente «no es Web», pero `NULL != "Web"` da `NULL` y la fila se descarta. Si se quisiera incluir, habría que escribir `(col("origen") != "Web") | col("origen").isNull()`.
110. La lista del paso 4 se construye con una **comprehension** de Python (Clase 21) sobre el resultado de `collect()`, que se explica en la Sección 8.
---

### Ejemplo 7.3 · Ordenar y deduplicar reservas de hotel

> Una central de reservas hoteleras revisa las reservas del fin de semana. Algunas se han registrado dos veces por un error de la web. Se ordenan, se obtienen las de mayor importe, los hoteles distintos y se eliminan las reservas repetidas.

```python
from pyspark.sql.functions import col

reservas = spark.createDataFrame(
    [("R-1", "Hotel Mar Azul", "Málaga", 3, 360.0),
     ("R-2", "Hotel Sierra", "Granada", 2, 210.0),
     ("R-3", "Hotel Mar Azul", "Málaga", 3, 360.0),
     ("R-4", "Hostal Centro", "Madrid", 1, 75.0),
     ("R-5", "Hotel Sierra", "Granada", 5, 540.0),
     ("R-6", "Hostal Centro", "Madrid", 2, 150.0)],
    "reserva STRING, hotel STRING, ciudad STRING, noches INT, importe DOUBLE",
)

print("1) Ordenar por ciudad (asc) y por importe (desc)")
reservas.orderBy(col("ciudad").asc(), col("importe").desc(), col("reserva")).show()

print("2) Las 3 reservas de mayor importe")
reservas.orderBy(col("importe").desc(), col("reserva")).limit(3).show()

print("3) Hoteles distintos")
reservas.select("hotel", "ciudad").distinct().orderBy("hotel").show()

print("4) Quitar duplicados según algunas columnas")
sin_dup = reservas.dropDuplicates(["hotel", "noches", "importe"])
print("   Filas antes:", reservas.count(), "| después:", sin_dup.count())
```

**Salida esperada:**

```plain text
1) Ordenar por ciudad (asc) y por importe (desc)
+-------+--------------+-------+------+-------+
|reserva|         hotel| ciudad|noches|importe|
+-------+--------------+-------+------+-------+
|    R-5|  Hotel Sierra|Granada|     5|  540.0|
|    R-2|  Hotel Sierra|Granada|     2|  210.0|
|    R-6| Hostal Centro| Madrid|     2|  150.0|
|    R-4| Hostal Centro| Madrid|     1|   75.0|
|    R-1|Hotel Mar Azul| Málaga|     3|  360.0|
|    R-3|Hotel Mar Azul| Málaga|     3|  360.0|
+-------+--------------+-------+------+-------+

2) Las 3 reservas de mayor importe
+-------+--------------+-------+------+-------+
|reserva|         hotel| ciudad|noches|importe|
+-------+--------------+-------+------+-------+
|    R-5|  Hotel Sierra|Granada|     5|  540.0|
|    R-1|Hotel Mar Azul| Málaga|     3|  360.0|
|    R-3|Hotel Mar Azul| Málaga|     3|  360.0|
+-------+--------------+-------+------+-------+

3) Hoteles distintos
+--------------+-------+
|         hotel| ciudad|
+--------------+-------+
| Hostal Centro| Madrid|
|Hotel Mar Azul| Málaga|
|  Hotel Sierra|Granada|
+--------------+-------+

4) Quitar duplicados según algunas columnas
   Filas antes: 6 | después: 5
```

---

**Highlights:**

111. `orderBy()` admite varias columnas: primero ordena por ciudad y, dentro de cada ciudad, por importe de mayor a menor.
112. R-1 y R-3 tienen la misma ciudad y el mismo importe (un **empate**). En un DataFrame repartido en particiones, el orden de los empates **no está garantizado**. Por eso se añade `col("reserva")` como último criterio: así el resultado es siempre el mismo.
113. `orderBy(...).limit(3)` es el patrón habitual para obtener un «top N».
114. `distinct()` se aplica después de `select()`: elimina las filas repetidas **de las columnas seleccionadas**.
115. `dropDuplicates()` considera iguales R-1 y R-3 porque coinciden en hotel, noches e importe, aunque su código de reserva sea distinto. Se queda con **una** de las dos, pero no se puede saber cuál: si importa, hay que decidirlo de otra forma.
116. `orderBy()` es una de las operaciones **más costosas** de Spark: para ordenar, tiene que mover datos entre particiones. Conviene ordenar solo cuando hace falta, normalmente al final.
---

## Sección 8. Acciones: traer resultados al programa

### Definición

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-025.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-026.png)

---

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-027.png)

---

### Sintaxis

```python
df.count()
df.first()
df.take(5)
df.head(5)
filas = df.collect()

for fila in filas:
    print(fila.columna, fila["columna"], fila[0])

fila.asDict()
```

---

### Ejemplo 8.1 · Alertas críticas de una monitorización de servidores

> 📖 El equipo de operaciones de una empresa de hosting recibe alertas de sus servidores. Se filtran las críticas (valor mayor de 90 %), se ordenan y se traen a Python con distintas acciones para preparar la lista de servidores a revisar.

```python
from pyspark.sql.functions import col

alertas = spark.createDataFrame(
    [("SRV-01", "cpu", 97.5), ("SRV-02", "memoria", 91.0),
     ("SRV-03", "disco", 88.2), ("SRV-04", "cpu", 99.1)],
    "servidor STRING, metrica STRING, valor DOUBLE",
)
criticas = alertas.filter(col("valor") > 90).orderBy(col("valor").desc())

print("count():", criticas.count())

primera = criticas.first()
print("first():", primera)
print("   Acceso por nombre:", primera.servidor, "| por clave:", primera["valor"],
      "| por posición:", primera[1])

print("take(2):", criticas.take(2))

filas = criticas.collect()
print("collect() devuelve una", type(filas).__name__, "de", len(filas), "elementos")
servidores = [fila.servidor for fila in filas]
print("Servidores a revisar:", servidores)
print("Fila como diccionario:", filas[0].asDict())
```

**Salida esperada:**

```plain text
count(): 3
first(): Row(servidor='SRV-04', metrica='cpu', valor=99.1)
   Acceso por nombre: SRV-04 | por clave: 99.1 | por posición: cpu
take(2): [Row(servidor='SRV-04', metrica='cpu', valor=99.1), Row(servidor='SRV-01', metrica='cpu', valor=97.5)]
collect() devuelve una list de 3 elementos
Servidores a revisar: ['SRV-04', 'SRV-01', 'SRV-02']
Fila como diccionario: {'servidor': 'SRV-04', 'metrica': 'cpu', 'valor': 99.1}
```

---

**Highlights:**

117. Cada acción (`count()`, `first()`, `take()`, `collect()`) lanza **su propio job**: Spark vuelve a ejecutar el plan cada vez. Se comprueba con **See performance** en Databricks (una consulta por acción) o en la pestaña **Jobs** de la Spark UI en local y en Docker (un job o más por acción).
118. `first()` devuelve un `Row`, que se imprime como `Row(servidor='SRV-04', ...)`. Se parece a una tupla con nombres de campo.
119. Los tres accesos del `Row` son equivalentes. `primera[1]` es la segunda columna, `metrica`.
120. Tras `collect()`, los datos ya son **objetos normales de Python**: una lista de `Row`. A partir de ahí se trabaja con comprehensions, bucles y diccionarios como en las clases anteriores.
121. Aquí `collect()` es seguro: después del filtro solo quedan 3 filas.
---

## Sección 9. Un pipeline completo con PySpark

### Definición

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-028.png)

---

**Buenas prácticas**

![Imagen](images/clase-26-pyspark-arquitectura-de-spark-y-primeros-dataframes/image-029.png)

---

### Sintaxis

```python
crudo = spark.read.csv(ruta, header=True)                # todo como string

limpio = (
    crudo
    .dropDuplicates(["id"])
    .withColumn("texto", F.initcap(F.trim(col("texto"))))
    .withColumn("numero", col("numero").try_cast("double"))
)

validas = limpio.filter(col("numero").isNotNull() & (col("estado") == "ok"))

resultado = validas.withColumn(...).select(...).orderBy(...)
```

---

### Ejemplo 9.1 · Limpieza de las entregas diarias de una empresa de reparto

> 📖 Una empresa de reparto de última milla exporta cada noche un CSV con las entregas del día. Los datos llegan sucios:
- Nombres de repartidores y ciudades con espacios y mayúsculas mezcladas.
- Estados escritos de formas distintas (`entregado`, `ENTREGADO`, `Entregado`).
- Pesos vacíos y tiempos de entrega no numéricos (`n/d`).
- Una entrega duplicada por un reintento del sistema de exportación.
Se quiere obtener, para las entregas **completadas con datos válidos**, el tipo de paquete según su peso (**pequeño** por debajo de 5 kg, **mediano** por debajo de 20 kg, **grande** el resto) y si se entregaron **a tiempo** (60 minutos o menos).

---

```python
from pathlib import Path

from pyspark.sql import functions as F
from pyspark.sql.functions import col

# 0. Fichero de origen: exportación nocturna del sistema de reparto
Path(f"{RUTA}/entregas_2026_11_10.csv").write_text(
    "id_entrega,repartidor,ciudad,peso_kg,minutos_entrega,estado\n"
    "ENT-001, marta díaz ,MADRID,2.4,35,entregado\n"
    "ENT-002,jorge pons,barcelona,15.0,82,ENTREGADO\n"
    "ENT-003,marta díaz,madrid,,40,entregado\n"
    "ENT-004,ana ruiz,Valencia,0.9,n/d,incidencia\n"
    "ENT-005,jorge pons,Barcelona,7.5,58,entregado\n"
    "ENT-006,ana ruiz,valencia,32.0,121,Entregado\n"
    "ENT-002,jorge pons,barcelona,15.0,82,ENTREGADO\n"
    "ENT-007,luis gil,Sevilla,4.2,47,devuelto\n",
    encoding="utf-8",
)

# 1. EXTRACCIÓN: todo como texto para que ninguna fila se pierda al leer
crudo = spark.read.csv(f"{RUTA}/entregas_2026_11_10.csv", header=True)
print("Filas leídas:", crudo.count())

# 2. TRANSFORMACIÓN
limpio = (
    crudo
    .dropDuplicates(["id_entrega"])
    .withColumn("repartidor", F.initcap(F.trim(col("repartidor"))))
    .withColumn("ciudad", F.initcap(F.trim(col("ciudad"))))
    .withColumn("estado", F.lower(F.trim(col("estado"))))
    .withColumn("peso_kg", col("peso_kg").try_cast("double"))
    .withColumn("minutos_entrega", col("minutos_entrega").try_cast("int"))
)

validas = limpio.filter(
    (col("estado") == "entregado")
    & col("peso_kg").isNotNull()
    & col("minutos_entrega").isNotNull()
)

resultado = (
    validas
    .withColumn(
        "tipo_paquete",
        F.when(col("peso_kg") < 5, "pequeño")
         .when(col("peso_kg") < 20, "mediano")
         .otherwise("grande"),
    )
    .withColumn("a_tiempo", col("minutos_entrega") <= 60)
    .select("id_entrega", "repartidor", "ciudad", "peso_kg",
            "tipo_paquete", "minutos_entrega", "a_tiempo")
    .orderBy("ciudad", "id_entrega")
)

# 3. RESULTADO (en una clase posterior se guardará en una tabla)
print("Filas tras quitar duplicados:", limpio.count())
print("Entregas válidas:", resultado.count())
resultado.show()

retrasadas = [fila.id_entrega for fila in resultado.filter(~col("a_tiempo")).collect()]
print("Entregas fuera de plazo:", retrasadas)
```

**Salida esperada:**

```plain text
Filas leídas: 8
Filas tras quitar duplicados: 7
Entregas válidas: 4
+----------+----------+---------+-------+------------+---------------+--------+
|id_entrega|repartidor|   ciudad|peso_kg|tipo_paquete|minutos_entrega|a_tiempo|
+----------+----------+---------+-------+------------+---------------+--------+
|   ENT-002|Jorge Pons|Barcelona|   15.0|     mediano|             82|   false|
|   ENT-005|Jorge Pons|Barcelona|    7.5|     mediano|             58|    true|
|   ENT-001|Marta Díaz|   Madrid|    2.4|     pequeño|             35|    true|
|   ENT-006|  Ana Ruiz| Valencia|   32.0|      grande|            121|   false|
+----------+----------+---------+-------+------------+---------------+--------+

Entregas fuera de plazo: ['ENT-002', 'ENT-006']
```

---

**Highlights:**

122. Seguimiento de las filas: se leen **8**; `dropDuplicates()` elimina la segunda `ENT-002` y quedan **7**; el filtro descarta 3 y quedan **4**.
123. Filas descartadas y por qué: `ENT-003` tiene el peso vacío (`NULL` tras `try_cast`), `ENT-004` tiene `n/d` en los minutos y su estado es `incidencia`, y `ENT-007` está `devuelto`.
124. `F.initcap(F.trim(...))` **anida** dos funciones: primero quita los espacios y después pone en mayúscula la primera letra de cada palabra. `" marta díaz "` se convierte en `"Marta Díaz"` y `"MADRID"` en `"Madrid"`.
125. El estado se pasa a minúsculas **antes** de filtrar. Sin esa normalización, `ENTREGADO` y `Entregado` se descartarían por error.
126. Las condiciones del filtro se reparten en varias líneas. El `&` al principio de cada línea deja claro que son condiciones que se suman.
127. `resultado.count()` y `resultado.show()` ejecutan el pipeline completo cada uno. Con 8 filas da igual; con millones de filas, cada acción repetida cuesta tiempo.
128. `~col("a_tiempo")` niega una columna booleana: se queda con las entregas en las que `a_tiempo` es `false`. Solo después de filtrar se usa `collect()`.
129. Este pipeline funciona igual con 8 filas que con 80 millones, y en cualquiera de los tres entornos: solo cambia la carpeta de `RUTA`. Es la idea central de Spark: el código describe **qué** hacer, y el entorno decide **dónde** y con cuántos núcleos se hace.
130. Si es el último ejemplo de la sesión y trabajas en local o en Docker, cierra la sesión con `spark.stop()` (Sección 0).
---

## Sección 10. Cuadro de decisiones

| Situación | Herramienta recomendada |
| --- | --- |
| Usar el mismo notebook en Databricks, en local y en Docker | La celda de configuración de la Sección 0, que define `spark` y `RUTA` |
| Usar Spark en un notebook de Databricks | La variable `spark`, que ya existe |
| Usar Spark en local (Tutorial 1) | `SparkSession.builder.appName(...).master("local[*]").getOrCreate()` |
| Usar Spark en el clúster Docker (Tutorial 2) | `SparkSession.builder.appName(...).getOrCreate()` (lee `spark-defaults.conf`) |
| Terminar de trabajar en local o en Docker | `spark.stop()` (en Databricks, nunca) |
| Generar una secuencia de números para pruebas | `spark.range(inicio, fin)` |
| Ver los datos como texto | `df.show()`, con `truncate=False` o `vertical=True` si no se leen bien |
| Explorar los datos como tabla | `display(df)` (en Jupyter, con `spark.sql.repl.eagerEval.enabled` activado) |
| Fijar el número de particiones de un DataFrame de prueba | `spark.range(..., numPartitions=n)` |
| Repartir los datos en otro número de particiones | `df.repartition(n)` |
| Saber en cuántas particiones están los datos (cualquier entorno) | Contar los valores distintos de `F.spark_partition_id()` |
| Saber en cuántas particiones están los datos (solo local y Docker) | `df.rdd.getNumPartitions()` |
| Ver cuánto ha tardado una consulta y qué ha hecho Spark | Databricks: **See performance** o **Query History**. Local y Docker: Spark UI en `http://localhost:4040` |
| Ver los workers y executors del clúster Docker | Master en `http://localhost:8080` y pestaña **Executors** de la Spark UI |
| Crear un DataFrame pequeño para pruebas | `spark.createDataFrame(lista_de_tuplas, esquema)` |
| Controlar los tipos de las columnas | Esquema explícito: texto DDL o `StructType` |
| Exigir que una columna nunca sea nula al crear el DataFrame | `NOT NULL` en DDL o `StructField(..., nullable=False)` |
| Ver el esquema de un DataFrame | `df.printSchema()` |
| Guardar ficheros en Databricks | Un volumen de Unity Catalog: `/Volumes/catalogo/esquema/volumen/` |
| Guardar ficheros en el clúster Docker | `/opt/datos/...`, la carpeta que ven todos los nodos |
| Guardar ficheros en local | Una carpeta sin espacios ni tildes, como `C:/SparkLocal/workspace/datos/` |
| Capturar un error de Spark que funcione en los tres entornos | `except Exception` (el tipo exacto cambia entre PySpark clásico y Spark Connect) |
| Explorar rápidamente un CSV | `spark.read.csv(ruta, header=True, inferSchema=True)` |
| Leer un CSV en un pipeline de producción | `spark.read.option(...).schema(esquema).csv(ruta)` |
| CSV con otro separador | `.option("sep", ";")` |
| Conservar las filas con datos incorrectos (como `NULL`) | `mode = "PERMISSIVE"` (por defecto) |
| Descartar las filas con datos incorrectos | `mode = "DROPMALFORMED"` |
| Detener el proceso si hay un solo dato incorrecto | `mode = "FAILFAST"` |
| Leer JSON Lines con estructuras anidadas | `spark.read.json(ruta)` y acceso con `"columna.campo"` |
| Comprobar que una transformación es correcta sin procesar datos | `df.columns` o `df.printSchema()` |
| Ver cómo va a ejecutar Spark una consulta | `df.explain()` |
| Elegir columnas o calcular expresiones | `select()` con `col()` y `.alias()` |
| Añadir o sustituir una columna | `withColumn()` |
| Una columna con un valor constante | `F.lit(valor)` |
| Valores según condiciones | `F.when(...).when(...).otherwise(...)` |
| Convertir el tipo de una columna | `.cast()` si los datos son fiables; `.try_cast()` si pueden venir mal |
| Renombrar o eliminar columnas | `withColumnRenamed()`, `drop()` |
| Limpiar textos | `F.trim()`, `F.lower()`, `F.upper()`, `F.initcap()` |
| Filtrar filas | `filter()` o `where()`, con `&`, `\|`, `~` y paréntesis |
| Filtrar por una lista de valores | `col("x").isin(lista)` |
| Filtrar por un rango | `col("x").between(a, b)` |
| Buscar valores ausentes | `isNull()` / `isNotNull()`, nunca `== None` |
| Obtener un «top N» | `orderBy(col(...).desc(), desempate).limit(n)` |
| Valores distintos de unas columnas | `select(...).distinct()` |
| Eliminar registros repetidos según una clave | `dropDuplicates(["clave"])` |
| Número de filas | `count()` |
| Usar en Python una o pocas filas | `first()`, `take(n)` |
| Usar en Python un resultado ya reducido | `collect()` |
| Traer a Python millones de filas | **Evitarlo**: filtrar o reducir antes |
| Acceder a los valores de una fila | `fila.columna`, `fila["columna"]`, `fila[i]`, `fila.asDict()` |

