# LABORATORIO 7. Ingesta de datos en el catálogo de Unity

## Paso 1. Exploración sin usar un portátil: Pipelines declarativos de Lakeflow Spark (opcional)

Lakeflow Spark Declarative Pipelines (anteriormente Delta Live Tables) es la forma recomendada de crear pipelines de ingesta de nivel de producción con orquestación automática, gestión de esquemas y garantías de procesamiento único.

Para explorar el editor de canalizaciones:

En la barra lateral, seleccione Trabajos y canalizaciones .
Seleccione Crear y luego Canalización ETL .
Revise las opciones para especificar un cuaderno de origen o un archivo SQL, nombrar el catálogo y el esquema de la canalización, y elegir un tipo de clúster.
Haz clic en Cancelar ; no necesitas crear ni ejecutar una canalización.

![1](images/1.png)

## Paso 2. Importar el cuaderno
Sigue estos pasos para importar el cuaderno de laboratorio a tu espacio de trabajo de Databricks:

En el espacio de trabajo de Databricks, haga clic en Espacio de trabajo en la barra lateral izquierda.
Navegue hasta o cree una carpeta donde desee almacenar el laboratorio (por ejemplo, /Usuarios//Laboratorios).
Haga clic en el menú ⋮ (kebab) o haga clic con el botón derecho en la carpeta y, a continuación, seleccione Importar .
Seleccione URL , introduzca la siguiente URL y haga clic en Importar : https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/07-ingest-data-into-unity-catalog.ipynb
Abra el cuaderno importado y, en el selector de computación de la parte superior, elija Computación sin servidor .

## Cuaderno resuelto

[Ver notebook resuelto](07-ingest-data-into-unity-catalog.ipynb)

Incluye los cuatro ejercicios completos: estructura de Unity Catalog, ingesta con PySpark, COPY INTO y resumen con CTAS, e ingesta incremental con Auto Loader y comprobación de idempotencia. Importa el archivo resuelto en Databricks y ejecuta sus celdas en orden. Requiere Unity Catalog y almacenamiento administrado configurado. Pendiente de ejecución en Databricks.
