# Lab 09: Implementar y gestionar las restricciones de calidad de datos en el catálogo de Unity

## Introducción

Eres ingeniero de datos en **ClearCover Insurance**, un proveedor de seguros ficticio. Cada día, llegan datos brutos de reclamaciones procedentes de oficinas regionales y corredores asociados. Desafortunadamente, los datos son inconsistentes: algunos registros carecen de identificadores requeridos, los importes de reclamación están formateados como cadenas o contienen valores negativos, las fechas ocasionalmente se deforman mal y el esquema fuente puede ganar silenciosamente nuevas columnas con el tiempo.

Tu misión es construir una **Pipeline Declarativa Lakeflow Spark** que imponga las restricciones de calidad de los datos en cada capa de la pipeline — detectando registros incorrectos antes de que lleguen a modelos actuariales y paneles de informes de informes.

Trabajas en los siguientes ejercicios:

| Ejercicio   | Tema                                                                |
| :---------- | :------------------------------------------------------------------ |
| Ejercicio 1 | Configurar la Plataforma de Datos de Seguros ClearCover (cuaderno)  |
| Ejercicio 2 | Explora problemas de calidad de datos en el Explorador de catálogos |
| Ejercicio 3 | Implementar la nulidad y la validación de estado                    |
| Ejercicio 4 | Añadir comprobaciones de tipo de datos usando col().cast()          |
| Ejercicio 5 | Gestionar la deriva del esquema con datos rescatados                |
| Ejercicio 6 | Ejecutar y supervisar la tubería                                    |

---

## 🤖 Código Genio — Úsalo siempre

A lo largo de cada ejercicio en este laboratorio, se **espera y se anima a usar Código Genio**. Cada ejercicio incluye una sugerencia para que comiences. Genie Code es tu programador de pareja: úsalo para generar código, entender errores y explorar alternativas.

## Para abrir Código Genie, selecciona el [icono de asistente](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg) apartado en el lado derecho de cualquier celda del bloc de notas, o utiliza el atajo de teclado.

## Requisitos previos

- Un **espacio de trabajo Azure Databricks Premium** provisionado usando [Lab 00: Configura tu entorno Azure Databricks](https://microsoftlearning.github.io/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/Instructions/Labs/00-setup.html).
- Estás familiarizado con los conceptos básicos de Python y PySpark.
- Has completado los laboratorios anteriores de esta ruta de aprendizaje (o te sientes cómodo con los conceptos básicos del catálogo de Unity).

---

## Importar el bloc de notas de configuración

1. En el espacio de trabajo Databricks, haz clic **en Espacio de trabajo** en la barra lateral izquierda.
2. Navega hasta o crea una carpeta donde quieras almacenar el laboratorio.
3. Haga clic en el menú **⋮** (kebab) o haga clic derecho en la carpeta y luego seleccione **Importar**.
4. Elige **URL,** introduce la siguiente URL y haz clic **en Importar**: `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints-unity-catalog.ipynb`
5. Abre el portátil importado y, en el selector de cálculo de la parte superior, elige **Computación sin servidor**.

---

## Ejercicio 1: Configurar la Plataforma de Datos de Seguros ClearCover

Ejecute todas las celdas del bloc de notas **de configuración 09-implement-manage-data-quality-constraints-unity-catalog** de arriba hacia abajo.

El bloc de notas crea los siguientes objetos:

| Objetivo                               | Descripción                                                                  |
| :------------------------------------- | :--------------------------------------------------------------------------- |
| insurance_lab catálogo                 | Espacio de nombres de nivel superior para la plataforma ClearCover Insurance |
| insurance_lab.esquema de bronce        | Datos de reclamaciones en bruto y no procesados recibidos de sistemas fuente |
| insurance_lab.esquema de plata         | Registros validados y seguros para tipos                                     |
| Esquema insurance_lab.gold             | Datos agregados de informes                                                  |
| volumen insurance_lab.bronze.raw_files | Zona de destino para archivos de reclamaciones CSV en bruto                  |
| insurance_lab.bronze.claims_raw        | Tabla Delta con 20 registros de reclamaciones en bruto                       |

Una vez que el bloc de notas termine, verifique los objetos en **el Explorador de catálogos** antes de continuar.

---

## Ejercicio 2: Explorar los problemas de calidad de los datos

Antes de escribir cualquier código de canalización, explora los datos en bruto para entender los problemas de calidad que necesitas solucionar.

### Tarea 2.1: Consultar la tabla de reclamaciones en bruto

Abre un nuevo editor de consultas SQL (o una celda de bloc de notas) y ejecuta:

sql

```sql
SELECT *
FROM insurance_lab.bronze.claims_raw
ORDER BY claim_id NULLS LAST;

```

Revisa los resultados y encuentra al menos una fila para cada uno de los siguientes problemas:

| Descendencia                   | Columna(s) a comprobar                            |
| :----------------------------- | :------------------------------------------------ |
| Identificador primario ausente | claim_id o customer_id es NULO                    |
| Fecha indesglosable            | claim_date contiene una cadena que no es de fecha |
| Cantidad inanalizable          | claim_amount contiene N/A o está vacío            |
| Cantidad negativa              | claim_amount es un número negativo                |
| Estado inválido                | el estado no es ABIERTO, PENDIENTE ni CERRADO     |

### Tarea 2.2: Inspeccionar el esquema

Ejecute lo siguiente para confirmar que claim_date y claim_amount se almacenan como STRING:

sql

```sql
DESCRIBE TABLE insurance_lab.bronze.claims_raw;

```

Estas columnas son intencionadamente cadenas en la capa de bronce. Los ejercicios de oleoducto aplicarán los tipos correctos durante la ingestión en plata.

![Notebook](09-implement-manage-data-quality-constraints-unity-catalog.ipynb)
---

## Ejercicio 3: Anulabilidad y validación de estado

### Tarea 3.0: Crear la tubería ETL e importar el archivo de la tubería

Antes de escribir cualquier código de pipeline, importa el archivo de pipeline de inicio y crea la Pipeline Declarativa Lakeflow Spark en Databricks.

**Importar el archivo de la canalización:**

1. En el espacio de trabajo Databricks, haz clic **en Espacio de trabajo** en la barra lateral izquierda.
2. Navega hasta la carpeta donde guardaste el cuaderno de laboratorio.
3. Haga clic en el menú **⋮** (kebab) o haga clic derecho en la carpeta y luego seleccione **Importar**.
4. Elige **URL,** introduce la siguiente URL y haz clic **en Importar**: `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints.py`
5. El archivo aparece en tu espacio de trabajo como un archivo fuente en Python; anota su ruta para el siguiente paso.

**Crear la canalización:**

1. En la barra lateral izquierda del espacio de trabajo Databricks, haga clic **en Trabajos y Canalizaciones**.
2. Haz clic **en Crear tubería ETL** (Python).
![1](images/1.png)
3. Haga clic en el **icono de engranaje (⚙️)** para abrir el cuadro de diálogo de configuración de la tubería y, a continuación, configure la tubería con los siguientes ajustes:
   | Ambientación         | Valor                                                  |
   | :------------------- | :----------------------------------------------------- |
   | Nombre de la tubería | **Pipeline de Calidad de Reclamaciones de ClearCover** |
   | Modo de tubería      | **Desencadenado**                                      |
   | Catálogo de destino  | **insurance_lab**, esquema **plata**                   |
   | Compute              | **Serverless**                                         |
4. En el editor de canalización, localice el **panel izquierdo** (explorador de activos). Abre su menú y **selecciona Importar**, luego busca tu archivo importado para añadirlo como código fuente de la canalización.`09-implement-manage-data-quality-constraints.py`

Abre el archivo de pipeline importado y mantenlo abierto durante los ejercicios 3–5. Ahora lo editarás para añadir restricciones de calidad de datos.

![2](images/2.png)
### Tarea 3.1: Añadir nulidad y expectativas de estado a claims_validated()

Abre 09-implement-manage-data-quality-constraints.py y añade las siguientes expectativas a la función *claims_validated().* Coloca a todos los decoradores entre y .`@dp.table(...)def claims_validated():`

| Nombre de la expectativa | Condición                                 | Acción            |
| :----------------------- | :---------------------------------------- | :---------------- |
| valid_claim_id           | `claim_id IS NOT NULL`                    | Drop              |
| valid_customer_id        | `customer_id IS NOT NULL`                 | Drop              |
| valid_status             | `status IN ('OPEN', 'PENDING', 'CLOSED')` | Warn (keep)       |
| valid_coverage           | `coverage_amount > 0`                     | Pipeline de fallo |

Úsalo para eliminar filas que violan la infracción, para advertir sin caer y para detener la tubería en caso de infracción.`@dp.expect_or_drop@dp.expect@dp.expect_or_fail`

> 🤖 **Pregunta a Código Genie:** *"Muéstrame cómo usar expect_or_drop, espera y expect_or_fail decoradores en una función Python de Lakeflow Spark Declarative Pipelines"*

---

## Ejercicio 4: Comprobaciones de tipos de datos

Las columnas claim_date y claim_amount llegan como cadenas. Cuando col().cast() no puede analizar un valor, devuelve NULL en lugar de generar un error. Puedes usar ese comportamiento para identificar y eliminar registros no válidos.

### Tarea 4.1: Aplicar col().cast() dentro de claims_validated()

Dentro del cuerpo de la función claims_validated(), **antes de la sentencia return**, añade dos llamadas withColumn:

1. Convierte claim_date de STRING a DATE usando `col('claim_date').cast('date')`
2. Convierte claim_amount de STRING a DECIMAL(12,2) usando `col('claim_amount').cast('decimal(12,2)')`

Las columnas transformadas reemplazan a las originales, así que las expectativas posteriores y los consumidores ven valores tipados.

> 🤖 **Código Ask Genie:** *"En PySpark, use withColumn y col().cast() para convertir una columna de dataframe en streaming de STRING a tipo DATE, y otra columna de STRING a DECIMAL(12,2). Muéstrame la sintaxis completa withColumn."*

### Tarea 4.2: Eliminar registros con fechas imposibles de analizar

Después del cast en la tarea 4.1, cualquier fila donde claim_date siga siendo NULL tenía un valor original inválido. Añade un decorador para eliminar estas filas:`@dp.expect_or_drop`

código

```
expectation name: valid_claim_date
condition:        claim_date IS NOT NULL

```

### Tarea 4.3: Eliminar registros con cantidades no analizables o faltantes

De forma similar, drop row donde no se pudieron claim_amount casting:

código

```
expectation name: valid_claim_amount
condition:        claim_amount IS NOT NULL

```

### Tarea 4.4: Eliminar registros con importes negativos de reclamaciones

Un importe negativo de reclamación es inválido en cualquier contexto de seguro. Elimina estas filas:

código

```
expectation name: non_negative_amount
condition:        claim_amount >= 0

```

> 💡 **Consejo:** Coloca a todos los decoradores de expectativas entre @dp.table(...) y def claims_validated():. Su orden no afecta al resultado — todas las expectativas se evalúan en cada fila.

> 🤖 **Ask Genie Code:** *"Estoy usando Lakeflow Spark Declarative Pipelines en Python. Después de aplicar col().cast() para convertir una columna de STRING a DATE, ¿qué condición de expectativa debo usar para eliminar filas donde falló el cast?"*

---

## Ejercicio 5: Gestionar la deriva de esquema con datos rescatados

ClearCover recibe expedientes de reclamaciones de varios corredores asociados. Ocasionalmente, un corredor añade columnas adicionales —como broker_reference o fraud_score— sin previo aviso. En lugar de bloquear la tubería cuando esto ocurre, quieres capturar datos inesperados en una columna separada para su investigación.

### Tarea 5.1: Implementar Auto Loader con modo de evolución del esquema de rescate

Complete la función claims_rescued() en 09-implement-manage-data-quality-constraints.py.

Utiliza spark.readStream con Auto Loader (formato cloudFiles) para leer archivos CSV desde:

código

```
/Volumes/insurance_lab/bronze/raw_files/

```

Confírelo con las siguientes opciones:

| Opción                         | Valor                                              |
| :----------------------------- | :------------------------------------------------- |
| cloudFiles.format              | CSV                                                |
| encabezado                     | Cierto                                             |
| cloudFiles.schemaLocation      | /Volúmenes/insurance_lab/bronce/raw_files/\_schema |
| cloudFiles.schemaEvolutionMode | rescate                                            |
| rescuedDataColumn              | \_rescued_data                                     |
| cloudFiles.inferColumnTypes    | Cierto                                             |

Elimina la sentencia **pass** y devuelve el readStream configurado.

> 🤖 **Código Ask Genie:** *"Escribe un bloque completo de readStream de PySpark Auto Loader usando CSV en formato cloudFiles con rescate schemaEvolutionMode y una columna \_rescued_data. Explica qué hace cada opción."*

> 💡 **Consejo:** Cuando el archivo fuente coincide con el esquema esperado, \_rescued_data será NULL para cada fila. Si un archivo futuro añade nuevas columnas (como fraud_score), sus valores se capturan como JSON en \_rescued_data en lugar de romper la canalización.

---
![Notebook](09-implement-manage-data.ipynb)
## Ejercicio 6: Ejecutar y monitorizar la tubería

Con el código de la tubería completado, ejecuta la canalización que creaste en el Ejercicio 3.

### Tarea 6.1: Guardar tu archivo de tubería

Asegúrese de haber guardado todos los cambios en 09-implement-manage-data-quality-constraints.py en el editor del espacio de trabajo antes de continuar.

### Tarea 6.2: Ejecutar la tubería

Haga clic **en Iniciar** para desencadenar una ejecución completa de la canalización. Espera a que termine la ejecución.

Observa el DAG de la tubería en la vista de gráficos. Deberías ver tres nodos del conjunto de datos:

- silver.claims_validated
- silver.claims_rescued
- gold.claims_summary

### Tarea 6.3: Monitorizar métricas de calidad de datos

1. En el gráfico de canalización, haga clic en el **nodo claims_validated** dataset.
2. En el panel derecho, abre la pestaña **Calidad de datos**.
3. Revise los resultados esperados y responda a lo siguiente:
   - ¿Qué expectativas **perdieron** récords, y cuántos?
   - ¿Qué expectativa **emitió advertencias** (mantuvo registros pero registró infracciones)?
   - ¿valid_coverage provocó un **fallo**? Si es así, esto indica una fila en la fuente con — investiga qué fila lo causó.`coverage_amount <= 0`

> 💡 **Consejo:** Si valid_coverage falla en la canalización, examine insurance_lab.bronze.claims_raw para las filas donde coverage_amount es cero o NULL. El mensaje de error en el registro de eventos de la tubería también mostrará el registro que viola la violación.

### Tarea 6.4: Consultar las tablas de salida

Ejecute las siguientes consultas para verificar la salida de la canalización:

sql

```sql
-- How many claims made it through all validations?
SELECT COUNT(*) AS valid_claim_count
FROM insurance_lab.silver.claims_validated;

-- What types and statuses appear in the validated silver layer?
SELECT claim_type, status, COUNT(*) AS count
FROM insurance_lab.silver.claims_validated
GROUP BY claim_type, status
ORDER BY claim_type, status;

-- Review the gold summary
SELECT *
FROM insurance_lab.gold.claims_summary
ORDER BY claim_type, status;

-- Did Auto Loader capture any rescued data?
SELECT claim_id, _rescued_data
FROM insurance_lab.silver.claims_rescued
WHERE _rescued_data IS NOT NULL;
```