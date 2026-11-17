# Laboratorio 11: Implementación de trabajos de Lakeflow con Azure Databricks

## Introducción

Eres ingeniero de datos en **TelConnect** , un proveedor regional de telecomunicaciones que gestiona millones de llamadas, mensajes SMS y sesiones de datos a diario. Cada evento genera un **Registro de Detalles de Llamada (CDR)** , que contiene la información básica de la actividad de la red. Estos datos deben fluir de forma fiable a través de un sistema de procesamiento de múltiples capas antes de que los equipos de operaciones puedan utilizarlos para generar informes sobre el rendimiento de la red y planificar la capacidad.

La tarea de hoy consiste en automatizar ese proceso utilizando **Lakeflow Jobs** . Deberás:

- **Ejecuta un cuaderno de arquitectura Medallion** parametrizado preconstruido (Bronce → Plata → Oro) que procese datos CDR.
- Crea un **trabajo de Lakeflow** en la interfaz de usuario de Azure Databricks que ejecute el cuaderno como una tarea orquestada.
- Pasa un `processing_date` **parámetro de trabajo** al cuaderno usando un valor de activador dinámico.
- Agregue una segunda tarea descendente con una **dependencia de tarea.**
- Configure un **activador de llegada de archivos basado en eventos** que se active cuando se registren nuevos archivos CDR en el volumen.
- Reemplace el activador de llegada de archivos con una **programación cron nocturna** para que el trabajo se ejecute automáticamente cada noche.
- Configura **las notificaciones de fallos** para que el equipo de operaciones de red reciba una alerta inmediata.
- Configure **políticas de reintento automático** para gestionar errores transitorios de almacenamiento en la nube.

---

## 🤖 Usa el código Genie durante todo este laboratorio.

Se espera y se recomienda que utilices **Genie Code** en cada ejercicio de programación. Úsalo para obtener sugerencias, explicaciones de errores, generar código repetitivo y explorar la API.

Para abrir Genie Code, seleccione el icono [icono de asistente](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg)situado en el lado derecho de cualquier celda del cuaderno o utilice el atajo de teclado.

---

## Requisitos previos

- Un **espacio de trabajo de Azure Databricks Premium** aprovisionado mediante [el Laboratorio 00: Configurar su entorno de Azure Databricks](https://microsoftlearning.github.io/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/Instructions/Labs/00-setup.html) .
- Tienes permiso para crear catálogos y esquemas en Unity Catalog.
- Conocimientos básicos de PySpark y Spark SQL.

---

## Parte 1: Ejecutar el cuaderno de la canalización

El cuaderno contiene cinco ejercicios que conforman el proceso de Bronce → Plata → Oro. Se proporcionan todas las celdas; ejecútelas en orden para configurar el entorno de datos que orquestará en la Parte 2.

### Importar el cuaderno

1. En tu espacio de trabajo de Databricks, haz clic en **Espacio de trabajo** en la barra lateral izquierda.
2. Navegue hasta la carpeta donde desea guardar el laboratorio o cree una nueva.
3. Haz clic en el **⋮** (menú kebab) o haz clic con el botón derecho en la carpeta y, a continuación, selecciona **Importar** .
4. Seleccione **URL** , introduzca la siguiente URL y haga clic en **Importar** : `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/11-implement-lakeflow-jobs.ipynb`
5. Abra el cuaderno importado y, en el selector de computación de la parte superior, elija Computación **sin servidor** .

### Ejecutar el cuaderno

1. Ejecuta las celdas **del Ejercicio 1** : esto crea el catálogo de Unity **telconnect_lab** con esquemas de bronce, plata y oro.
2. En **el ejercicio 2** , ejecute la primera celda para crear el volumen **raw_uploads** y descargar automáticamente **el archivo telecom_cdrs.csv** desde GitHub a dicho volumen.
3. Continúe procesando todas las celdas restantes a través **del Ejercicio 5** .

> **Consejo:** Cada celda está marcada con ✅. Lea el código Markdown que aparece encima de cada celda para comprender qué hace el paso antes de ejecutarlo; este contexto le será útil al configurar el trabajo de Lakeflow en la Parte 2.

---

## Parte 2: Orquestación con trabajos de Lakeflow (ejercicios de interfaz de usuario)

Estos ejercicios constituyen la base de este laboratorio. Mediante la interfaz de usuario de Azure Databricks **Jobs & Pipelines** , conectarás el cuaderno que acabas de ejecutar con un trabajo automatizado de nivel de producción que incluye desencadenadores, programaciones, notificaciones y políticas de reintento.

> 🤖 **Recordatorio de Genie Code:** Abre Genie Code en la barra lateral del cuaderno o del espacio de trabajo. Para pasos que solo requieren interfaz de usuario, hazle preguntas como *"¿Cómo agrego un activador de llegada de archivos a un trabajo de Lakeflow?"* para obtener orientación contextual rápidamente.

---

### Ejercicio 1: Crear un trabajo de Lakeflow con el cuaderno de canalización CDR

#### Crear el trabajo

1. En la barra lateral izquierda, haga clic en **Trabajos y canalizaciones** .
2. Haz clic en **Crear trabajo** .
3. Reemplace el nombre de trabajo predeterminado con `TelConnect CDR Pipeline`.

![1](images/1.png)
#### Configurar la primera tarea

1. En el editor de tareas, introduzca el nombre de la tarea `process_cdrs`.
2. En el menú desplegable **Tipo** , seleccione **Cuaderno** .
3. En el menú desplegable **Origen** , seleccione **Espacio de trabajo** y, a continuación, busque la ruta del cuaderno que importó ( *11-implement-lakeflow-jobs* ).
4. En el selector **de Computación** , elija **Sin servidor** .
5. Haz clic en **Guardar tarea** .

![2](images/2.png)
#### Agregar un parámetro de trabajo

1. En el panel **Detalles del trabajo** de la derecha, desplácese hasta la sección **Parámetros** y haga clic en **Agregar** .
2. Establezca la clave en `processing_date`y el valor en \`\`.

> Este valor dinámico inserta la fecha en la que se activó la tarea, coincidiendo con el valor predeterminado del widget en el cuaderno.

1. Haga clic en **Guardar** en el parámetro.

![3](images/3.png)
#### Verificar

1. En el gráfico de tareas, confirme que **process_cdrs** aparece como el único nodo.
2. Haz clic en **Ejecutar ahora** para probar la tarea manualmente.
3. En la pestaña **Ejecuciones** , espere a que finalice la ejecución y confirme que todas las celdas del cuaderno se han ejecutado correctamente.

---

### Ejercicio 2: Agregar una tarea de notificación descendente

En un flujo de trabajo real, es posible que desee una segunda tarea para enviar un informe resumido una vez que finalice la tarea de procesamiento de CDR. Aquí se simula esto con una breve tarea SQL que lee de la tabla Gold.

El tipo de tarea **de consulta SQL** no acepta SQL en línea; solo puede hacer referencia a una consulta que ya se haya guardado en el editor SQL. Por lo tanto, primero debe crear y guardar la consulta y luego agregarla a la tarea.

#### Crea y guarda la consulta SQL.

1. En la barra lateral izquierda, haga clic en **Editor SQL** .
2. Cree una nueva consulta SQL y elija un **almacén SQL sin servidor** disponible .
3. Pegue la siguiente consulta en el editor:

   SQL
   ```sql
   SELECT region, network_type, total_calls, drop_rate_pct
   FROM telconnect_lab.gold.network_summary
   ORDER BY drop_rate_pct DESC;

   ```
4. Haz clic en **Ejecutar** para confirmar que la consulta funciona.
5. Haga clic en el nombre de la consulta en la parte superior (por ejemplo, *Nueva consulta 2026-…* ) y cámbiele el nombre a `summarize_gold_query`.
6. Haz clic en **Guardar** .

#### Agregue la tarea de consulta SQL al trabajo.

1. Vuelva al editor de trabajos **de TelConnect CDR Pipeline** y haga clic en **+ Agregar tarea** debajo de **process_cdrs** .
2. Nombra la tarea `summarize_gold`.
3. En el menú desplegable **Tipo** , seleccione **Consulta SQL** .
4. En el menú desplegable **de consulta SQL** , busque y seleccione **summarize_gold_query** .
5. En el selector **de almacén SQL** , elija un almacén SQL sin servidor disponible.
6. Confirme que **Depends on** ya está configurado en **process_cdrs** y que la condición **Run if dependencies es All succeeded** .
7. Haz clic en **Guardar tarea** .

#### Verificar el DAG

1. Revise la vista DAG. Debería ver lo siguiente:

   código
   ```
   process_cdrs → summarize_gold

   ```

---

### Ejercicio 3: Configurar un disparador de llegada de archivos

TelConnect deposita nuevos archivos CDR en el volumen a intervalos irregulares durante todo el día. En lugar de realizar sondeos según un horario fijo, se configura la tarea para que se ejecute automáticamente cada vez que llegue un nuevo archivo.

1. En el panel **Detalles del trabajo , en Programaciones y activadores** , haga clic en **Agregar activador** .
2. En el menú desplegable **Tipo de activador** , seleccione **Llegada de archivo** .
3. En el campo **Ubicación de almacenamiento** , introduzca:

   código
   ```
   /Volumes/telconnect_lab/bronze/raw_uploads/

   ```
4. En **Opciones avanzadas** , configure **Esperar después del último cambio** en `60`segundos.
   > Esto agrupa la llegada rápida de archivos en una sola ejecución de trabajo, lo cual resulta útil cuando llegan varios lotes de CDR en rápida sucesión.
5. Haz clic en **Guardar** .

> **Nota:** Este laboratorio utiliza un solo activador a la vez y no requiere la versión preliminar **de Activadores Múltiples** Beta. En el siguiente ejercicio, eliminará el activador de llegada de archivos y lo reemplazará con una programación nocturna. Pausar un activador no elimina su configuración.

![4](images/4.png)

---

### Ejercicio 4: Reemplace el activador de llegada de archivos con una programación nocturna.

El equipo de operaciones de TelConnect espera que la tabla resumen Gold se actualice todas las noches a las 02:00 (hora de Ámsterdam) para que los paneles estén actualizados antes de que comience el turno de la mañana. Cambie la configuración de activación por eventos a activación programada.

1. En el panel **de detalles del trabajo** , en **Programaciones y activadores** , localice el activador de llegada de archivos y seleccione **Eliminar** . Confirme la eliminación si se le solicita.
2. Seleccione **Agregar activador** .
3. Confirme que **el estado del disparador** sea **Activo** y establezca **el tipo de disparador** en **Programado** .
4. En **Tipo de programación** , seleccione **Programación** , no **Intervalo** .
5. Seleccione **Mostrar sintaxis de cron** y, a continuación, introduzca la siguiente expresión cron:

   código
   ```
   0 0 2 * * ?

   ```
   > Esta expresión significa: en el segundo 0, minuto 0, hora 2, todos los días del mes, todos los meses, cualquier día de la semana.
6. En el menú desplegable de zona horaria junto al horario, seleccione **Europa/Ámsterdam** . La diferencia horaria UTC que se muestra varía según el horario de verano.
7. Seleccione **Guardar** .

![5](images/5.png)
#### Verificar la expresión cron

1. Tras guardar, confirme que **en Programaciones y activadores** solo se muestra el activador programado. Verifique que la programación se ejecute todos los días a **las 02:00** en la zona horaria **Europa/Ámsterdam .**

---

### Ejercicio 5: Configurar notificaciones de fallos

El equipo de operaciones de red debe ser alertado de inmediato si falla el proceso de CDR; una ejecución fallida podría retrasar la detección de fallos y la generación de informes de SLA de red.

#### Agregar notificación de fallo a nivel de trabajo

1. En el panel **de detalles del trabajo** , desplácese hasta **Notificaciones de trabajo** y haga clic en **Editar notificaciones** .
2. Haz clic en **Agregar notificación** .
3. Seleccione **Dirección de correo electrónico** e ingrese su correo electrónico.
4. Seleccione el tipo de evento **de fallo** .
5. Opcionalmente, también puede seleccionar la **opción "Advertencia de duración"** y establecer un umbral de `30`minutos.
6. Haz clic en **Guardar** .

![6](images/6.png)
#### Agregar notificación de reintento a nivel de tarea

1. Seleccione la tarea **process_cdrs** en el gráfico de tareas para abrir su configuración.
2. En el panel de tareas, desplácese hasta **Notificaciones** y haga clic en **Agregar** .
3. Elija **Dirección de correo electrónico** (la misma dirección), seleccione **Error** y marque **Silenciar notificaciones hasta el último reintento** .
   > Esto evita el envío masivo de notificaciones cuando se reintenta la tarea. Solo recibirá una alerta si todos los intentos de reintento fallan.
4. Haz clic en **Guardar tarea** .

---

### Ejercicio 6: Configurar reintentos automáticos

Los archivos CDR se leen desde el almacenamiento en la nube, y los errores transitorios de red o la limitación del almacenamiento son causas comunes de fallos de tareas de corta duración. Configurar los reintentos permite que el proceso se recupere sin intervención manual.

#### Configurar reintentos a nivel de tarea en process_cdrs

1. Seleccione la tarea **process_cdrs** en el gráfico de tareas.
2. En el panel de configuración de tareas, haga clic en **+ Agregar** junto a **Reintentos** .
3. Establezca **el contador de reintentos** en `2`.
4. Establezca **el intervalo de reintento** en `60`segundos.
5. Haz clic en **Guardar tarea** .

![7](images/7.png)
#### Configurar un umbral de tiempo de espera

1. En la misma configuración de tareas, haga clic en **Umbrales de métricas** .
2. Establezca la **métrica** en **Duración de ejecución** .
3. Establezca **la advertencia** en `20`minutos.
4. Establezca **el tiempo de espera** en `30`minutos.
5. Haz clic en **Guardar tarea** .

> Si el cuaderno se bloquea (por ejemplo, si una consulta se detiene debido a una gran acumulación de registros CDR), el tiempo de espera garantiza que la tarea falle correctamente para que se active el mecanismo de reintento en lugar de que la tarea se ejecute indefinidamente.

![8](images/8.png)
---

### Ejercicio 7: Ejecutar y supervisar el trabajo completo

1. En el editor de trabajos **de TelConnect CDR Pipeline** , haga clic en **Ejecutar ahora** .
2. Dirígete a la pestaña **"Ejecuciones"** y haz clic en la ejecución activa para abrir los detalles de la misma.
3. Observe cómo se ejecutan secuencialmente ambas tareas (process_cdrs y summarize_gold).
4. Haz clic en **process_cdrs** en la línea de tiempo de ejecución para ver:
   - La salida del cuaderno (resultado de cada celda)
   - El valor del parámetro de trabajo pasado (processing_date)
   - Los valores de tarea establecidos por dbutils.jobs.taskValues.set()
5. Una vez finalizadas ambas tareas, verifique que el estado de ejecución sea **Correcto** .

![9](images/9.png)