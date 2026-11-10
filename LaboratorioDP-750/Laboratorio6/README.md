# LABORATORIO 6

## Paso 1. Importar el cuaderno de laboratorio

En tu espacio de trabajo de Azure Databricks, haz clic en Espacio de trabajo en la barra lateral izquierda.
Navegue hasta la carpeta donde desea guardar este laboratorio o cree una nueva.
Haz clic en el menú ⋮ (kebab) que aparece junto a la carpeta y, a continuación, selecciona Importar .
Seleccione URL , introduzca la siguiente URL y haga clic en Importar : https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/06-design-implement-data-modeling-unity-catalog.ipynb
Abra el cuaderno importado y, en el selector de computación de la parte superior, elija Computación sin servidor .

![1](images/1.png)
---

## Paso 2. Terminar el ejercicio 1 del cuaderno

![2](images/2.png)

## Paso 3. Antes de abrir el cuaderno: Explore las tablas administradas frente a las tablas externas en el Explorador de catálogos.
Esta tarea no requiere código de notebook y debe completarse utilizando la interfaz de usuario de Databricks .

Comparación entre almacenamiento de tablas gestionado y externo
Cuando hayas completado el Ejercicio 1 en el cuaderno (que crea tu catálogo y tablas), vuelve aquí y realiza los siguientes pasos.

⚠️ Primero completa el Ejercicio 1 en el cuaderno y luego regresa aquí.

En tu espacio de trabajo de Databricks, haz clic en Catálogo en la barra lateral izquierda para abrir el Explorador de catálogos .
Amplíe el catálogo banking_lab y luego el esquema silver .
Haz clic en la tabla dim_customer para abrir su panel de detalles.
En la pestaña Detalles , localice el campo Ubicación de almacenamiento .
Tenga en cuenta que la ruta de almacenamiento la gestiona Unity Catalog; no especificó una UBICACIÓN al crear la tabla.
Esta es una tabla administrada : Unity Catalog controla tanto los metadatos como los archivos de datos subyacentes.

![3](images/3.png)


Repita la misma inspección para la tabla fact_transactions .

![4](images/4.png)


Tenga en cuenta la información de agrupamiento que aparece para fact_transactions ; esto confirma que el agrupamiento líquido está activo.
Para la plataforma de análisis de Northbank, las tablas gestionadas son la opción correcta, ya que se benefician del mantenimiento automático y de una gobernanza más sencilla.

## Paso 4. Ahora regresa al cuaderno y continúa con el Ejercicio 2 .

[Ver notebook resuelto](06-design-implement-data-modeling-unity-catalog.ipynb)