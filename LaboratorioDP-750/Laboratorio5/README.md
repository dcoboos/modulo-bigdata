# LABORATORIO 5

## Paso 1. Antes de abrir el cuaderno: Consulte el linaje de datos en el Explorador de catálogos.

Tras completar el Ejercicio 1 en el cuaderno (que crea las tablas), vuelva aquí y siga estos pasos para explorar visualmente el linaje en el Explorador de catálogos . Esta es una tarea de interfaz de usuario y no requiere código del cuaderno.

![1](images/1.png)
⚠️ Primero completa el Ejercicio 1 en el cuaderno y luego regresa aquí.

Ver linaje de la tabla
En tu espacio de trabajo de Azure Databricks, selecciona Catálogo en la barra lateral izquierda para abrir el Explorador de catálogos.
Navegue a automotive_catalog > governance_lab .
Seleccione la tabla vehicle_telemetry .
Seleccione la pestaña Linaje .
Seleccione Ver gráfico de linaje para abrir la visualización interactiva del linaje.
Observe las relaciones aguas arriba y aguas abajo. Note que el gráfico muestra:
![3](images/3.png)

¿Qué cuadernos o trabajos escribieron en la mesa?

**El cuaderno 5 creado anteriormente**
¿Qué tablas o vistas posteriores dependen de ella?
Ver linaje a nivel de columna
![2](images/2.png)
Sin salir de la pestaña Linaje , seleccione el nodo de la tabla service_records .

**A partir de este paso no puedo hacerlo debido a que por un error del codigo del ejercicio no se crean las tablas correspondientes al ejercicio**

![4](images/4.png)

Seleccione una columna (por ejemplo, vehicle_id ) para explorar a qué columnas anteriores se remonta.
Ver historial de la tabla
Navegue hasta la tabla vehicle_telemetry en el Explorador de catálogos.
Seleccione la pestaña Historial .
Observe el historial de versiones: cada fila representa una operación (escritura, actualización, VACUUM, etc.).
Este historial puede servir como registro de auditoría para comprender quién modificó la tabla y cuándo.