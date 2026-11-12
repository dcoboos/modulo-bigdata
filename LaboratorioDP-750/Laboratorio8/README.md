# Laboratorio 08: Limpiar, transformar y cargar datos en el catálogo de Unity.


## Paso 1. Importar el cuaderno
En el espacio de trabajo de Databricks, haga clic en Espacio de trabajo en la barra lateral izquierda.

Navegue hasta la carpeta donde desea guardar el laboratorio o cree una nueva.

Haga clic en el menú ⋮ (kebab) o haga clic con el botón derecho en la carpeta y, a continuación, seleccione Importar .

Seleccione URL , introduzca la siguiente URL y haga clic en Importar : https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/08-cleanse-transform-load-data-into-unity-catalog.ipynb

Abra el cuaderno importado y, en el selector de computación de la parte superior, elija Computación sin servidor .

![1](images/1.png)

## Paso 2. Tarea sin uso de portátil: Crear un perfil de datos en el Explorador de catálogos.

Tras completar el Ejercicio 1 (la configuración del entorno), puede crear un perfil de datos para la tabla realestate_lab.bronze.listings mediante la interfaz de usuario del Catálogo de Unity. Esta tarea se realiza mediante la interfaz de usuario y no requiere código.

- Abra el Explorador de catálogos desde el panel de navegación izquierdo.
- Navegue al catálogo de realestate_lab → esquema bronce → tabla de listados .
![2](images/2.png)
- Seleccione la pestaña Calidad y, a continuación, seleccione Habilitar para abrir el cuadro de diálogo de Supervisión de la calidad de los datos .
![3](images/3.png)
- En la tarjeta Perfilado de datos , seleccione Configurar para abrir el cuadro de diálogo Crear monitor .
- En Perfilado → Tipo de perfil , seleccione Instantánea ; esto es adecuado para una tabla de uso general como los listados.
![4](images/4.png)
- Seleccione Crear para crear el monitor y generar el primer perfil.
- Una vez creado el monitor, abra el panel de control generado (seleccione Ver panel de control en la pestaña Calidad) y seleccione Actualizar para rellenarlo. Si posteriormente necesita regenerar las métricas, vuelva a la pestaña Calidad y seleccione Actualizar y refrescar .
- Explora las métricas generadas. Observa:
- Recuento de valores nulos : ¿qué columnas tienen la mayor cantidad de valores faltantes?
- Recuentos distintos : ¿hay alguna columna donde aparezcan valores inesperados?
- Distribuciones de valores : ¿cuál es la dispersión de los valores de precio de lista ?
- Esto te proporciona una visión general visual y estadística de los datos antes de comenzar a limpiarlos mediante programación.

![5](images/5.png)

## CUADERNO CON LOS EJERCICIOS HECHOS

[Cuaderno con los ejercicios resueltos](08-cleanse-transform-load-data-into-unity-catalog.ipynb)