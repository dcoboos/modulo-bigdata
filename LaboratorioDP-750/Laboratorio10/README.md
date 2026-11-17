# Laboratorio 10: Diseñar e implementar pipelines de datos con Azure Databricks

## Introducción

Eres ingeniero de datos en **GlobStay**, un grupo de hostelería que gestiona reservas en cinco propiedades hoteleras que abarcan resorts de playa, lodges de montaña, posadas en el centro de la ciudad y hoteles de tránsito aeroportuario. GlobStay ejecuta una cadena de operaciones por lotes nocturna que incorpora datos brutos de reservas de los sistemas de gestión de propiedades, los limpia y valida, y produce análisis de ingresos para el equipo directivo.

En este laboratorio diseñas e implementas esa pipeline de principio a fin. Tú harás:

- Construir una **arquitectura de medallón** (bronce → plata → oro) para datos de reservas hoteleras
- **Escribe tareas de notebook parametrizadas y reutilizables** que pueden ser orquestadas por un trabajo Lakeflow
- Añade **gestión de errores** para que las tareas individuales puedan fallar de forma correcta y señalar su estado a las tareas posteriores
- Configurar un **trabajo Lakeflow** con dependencias de tareas, políticas de reintentos y notificaciones
- Explorar **flujos condicionales de tareas** (ramificación If/else) para enrutamiento basado en los resultados de calidad de datos

---

## 🤖 Usa Código Genio en todo este laboratorio

Se espera y se recomienda que uses el **Código Genio** en cada ejercicio. Úsalo para recibir sugerencias, explicar errores, generar listas estándar y explorar APIs.

Para abrir Código Genie, selecciona el [icono de asistente](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg) apartado en el lado derecho de cualquier celda del bloc de notas, o utiliza el atajo de teclado.

> **Ejemplo de indicación:** *"Ayúdame a escribir una sentencia PySpark que desduplique un DataFrame en la columna booking_id y filtre filas donde rate_per_night es menor o igual a cero."*

---

## Requisitos previos

- Un **espacio de trabajo Azure Databricks Premium** provisionado usando [Lab 00: Configura tu entorno Azure Databricks](https://microsoftlearning.github.io/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/Instructions/Labs/00-setup.html).
- Tienes permiso para crear catálogos y esquemas en el Catálogo de Unity.
- Familiaridad básica con PySpark y Spark SQL.

---

## Parte 1: Ejercicios con cuaderno (arquitectura de medallones + manejo de errores + parámetros)

### Importar el bloc de notas

1. En tu espacio de trabajo Databricks, haz clic **en Espacio** de trabajo en la barra lateral izquierda.
2. Navega hasta o crea una carpeta donde quieras almacenar el laboratorio.
3. Haga clic en la **⋮** (menú kebab) o haga clic derecho en la carpeta y luego seleccione **Importar**.
4. Elige **URL,** introduce la siguiente URL y haz clic **en Importar**: `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/10-design-implement-data-pipelines.ipynb`
5. Abre el portátil importado y, en el selector de cálculo de la parte superior, elige **Computación sin servidor**.

### Realiza los ejercicios del cuaderno

El cuaderno contiene cinco ejercicios. Ejecuta las celdas de configuración proporcionadas y luego completa cada celda de desafío.

> **Propina:** Las celdas de desafío contienen instrucciones en los comentarios. Las celdas marcadas con ✅ ya están proporcionadas — simplemente ejecútalas.

***DEBIDO A MIS PERMISOS DE LA SUBSCRIPCION DE AZURE MI PERFIL NO ESTA AUTORIZADO PARA CREAR CATALAGO Y SCHEMA***

![alt text](image.png)
---

## Parte 2: Orquestar con trabajos de Lakeflow (ejercicios de interfaz de usuario)

Estos ejercicios utilizan la interfaz de Azure Databricks. Ya has construido la lógica del bloc de notas — ahora vas a unir esos blocs de notas en una cadena de procesos multitarea de nivel producción.

> **Nota:** Para este ejercicio, consultarás el cuaderno que importaste en la Parte 1. En un proyecto real crearías blocs de notas separados para cada capa. Para fines de demostración, configurarás el mismo portátil tres veces con parámetros diferentes.

### Ejercicio: Crear un trabajo de pipeline multitarea

1. En la barra lateral izquierda, haz clic **en Trabajos y Canalerías**.
2. Haz clic **en Crear trabajo**.
3. En la parte superior, sustituye el nombre predeterminado del trabajo por .`GlobStay Booking Pipeline`

#### Tarea 1 — Ingir datos de bronce

1. En el editor de tareas, introduzca el nombre de la tarea.`ingest_bronze`
2. En el desplegable **Tipo**, **selecciona Bloc de notas**.
3. En el desplegable **Origen**, **selecciona Espacio de trabajo** y luego elige la ruta al bloc de notas que importaste.
4. En el campo **Computar**, seleccione **Sin servidor**.
5. Haz clic **en Guardar tarea**.

#### Tarea 2 — Limpiar los datos de plata

1. Haz clic **en + Añadir tarea** debajo de la Tarea 1 (esto establece automáticamente una dependencia de la Tarea 1).
2. Nombra la tarea, **escribe Notebook**, misma ruta del notebook, **Computación sin servidor**.`clean_silver`
3. En **Parámetros**, añade una clave con el valor .`layersilver`
4. Bajo **Retries**, establezce:
   - **Recuento de reintentos:** `2`
   - **Intervalo de reintento:** segundos`60`
5. Haz clic **en Guardar tarea**.

#### Tarea 3 — Datos agregados de oro

1. Haz **clic en + Añadir tarea** debajo de la Tarea 2.
2. Nombra la tarea, **escribe Notebook**, misma ruta del notebook, **Computación sin servidor**.`aggregate_gold`
3. En **Parámetros**, añade una clave con el valor .`layergold`
4. Haz clic **en Guardar tarea**.

#### Verifique el DAG

1. Revisa la vista DAG. Deberías ver tres nodos dispuestos secuencialmente:

   código
   ```text
   ingest_bronze → clean_silver → aggregate_gold
   ```

2. Fíjate en que la Tarea 2 y la Tarea 3 muestran cada una "Depende de" la tarea anterior.

#### Añadir notificaciones de fallo

1. En el **panel de detalles del trabajo a la derecha**, desplácete hasta la sección **Notificaciones de trabajo**.
2. Haz clic **en Editar notificaciones**.
3. Haz clic **en Añadir notificación**, **elige En caso de fallo** e introduce tu dirección de correo electrónico.
4. Opcionalmente, activa **las notificaciones en silencio hasta el último reintento** para evitar fatiga por alertas durante los intentos.
5. Haz clic **en Guardar**.

#### Ejecuta el trabajo

1. Haz clic **en Ejecutar ahora** (arriba a la derecha).
2. En la pestaña **Ejecuciones**, observe cada tarea ejecutándose en secuencia.
3. Haz clic en una tarea en la línea de tiempo de ejecución para ver su salida, registros y duración.

---

### Ejercicio: Añadir un flujo de tareas condicional para el enrutamiento de calidad de datos

En una pipeline real, podrías querer enrutar la ejecución de forma diferente según si se detectaron problemas de calidad de los datos. Este ejercicio añade una **tarea de condición If/else** que se ramifica basándose en un umbral hipotético de calidad de datos.

1. Volver al editor de trabajos **de la GlobStay Booking Pipeline**.
2. Haz clic **en + Añadir tarea** junto a Tarea 3 (desmarca primero Tarea 3 para evitar una dependencia).
3. Nombra la tarea, escribe **Bloc de notas**, mismo camino del bloc de notas.`check_quality`
4. Configura esta tarea para que dependa de **clean_silver**.
5. Haz clic **en + Añadir tarea**.
6. En el desplegable **Tipo**, seleccione **condición Si/si no**.
7. Dilo.`quality_gate`
8. Configura esta tarea para que dependa de **check_quality**.
9. En la sección **Condición**, rellena los tres campos por separado:

   | Campo     | Valor |
   | :-------- | :---- |
   | Condición | \`\`  |
   | Operador  | `>`   |
   | Valor     | `5`   |

10. Para la ruta **Si es verdadera**, añade una tarea llamada (Cuaderno, misma ruta).`alert_data_issues`
11. Para la ruta **If false**, añade una tarea llamada (Notebook, misma ruta).`proceed_gold`
