# Laboratorio 1 — Explorar Azure Databricks

## Ejercicio 1: Navegar por la interfaz de usuario del espacio de trabajo de Azure Databricks

Antes de escribir cualquier código, exploraremos el entorno de Azure Databricks. Familiarizarse con la interfaz de usuario ayudará a trabajar de forma más eficiente a lo largo del curso.

### Tarea 1: Explorar la barra lateral del espacio de trabajo

1. En el espacio de trabajo de Azure Databricks, observar la **barra lateral izquierda** e identificar las siguientes secciones:
   - **Espacio de trabajo**: carpetas personales y compartidas para cuadernos y archivos.
   - **Recientes**: objetos abiertos recientemente.
   - **Catálogo**: activos de datos de Unity Catalog (tablas, volúmenes y esquemas).
   - **Trabajos y canalizaciones**: flujos de trabajo automatizados.
   - **Computación**: gestión de clústeres y almacenes SQL.
   - **Mercado**: datos y soluciones de socios.
2. Hacer clic en **+ Nuevo** (en la parte superior de la barra lateral) y revisar los tipos de objetos disponibles: cuadernos, consultas, clústeres, paneles, etc. **No crear nada todavía**; esta tarea es únicamente de exploración.
3. Utilizar la **barra de búsqueda** de la parte superior para buscar `routes`. Por ahora no debería aparecer ningún resultado; la búsqueda se utilizará más adelante para localizar los activos de datos después de la ingesta.

![1](images/1.png)
### Tarea 2: Explorar Genie Code

**Genie Code** es una herramienta de programación asistida por inteligencia artificial integrada en Azure Databricks. Puede generar código, explicar errores, sugerir mejoras y responder preguntas sin salir de la interfaz. Se recomienda su uso en este y en los siguientes laboratorios.

1. Desde la página principal de Azure Databricks, hacer clic en el [icono de Genie Code](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/media/genie-code.svg), situado en la esquina superior derecha, para abrir su panel.
2. Escribir la siguiente indicación y observar la respuesta:

   ```text
   What can I do with Azure Databricks as a data engineer?
   ```

3. Revisar la respuesta y observar cómo Genie Code ofrece orientación contextual adaptada al espacio de trabajo.

> **Consejo:** A partir de ahora, cuando se solicite escribir código o SQL, se puede utilizar Genie Code para describir lo que se necesita en lenguaje natural y después revisar, adaptar y ejecutar el código sugerido.

![2](images/2.png)

### Tarea 3: Cargar un conjunto de datos de transporte de ejemplo

CityMoves Transit ha proporcionado un archivo CSV con información de rutas. El objetivo es subirlo al espacio de trabajo mediante la interfaz de ingesta de datos, para utilizarlo en prácticas posteriores.

#### Crear un volumen en Unity Catalog

Antes de subir el archivo, es necesario crear un **volumen**:

1. En la barra lateral de Databricks, hacer clic en **Catálogo**.
2. En el Explorador de catálogos, expandir el catálogo **`adb-dp750`** y después el esquema **`default`** (predeterminado).
3. Hacer clic en el menú **⋮** junto a **`default`** y seleccionar **Crear > Volumen**.
4. Escribir `lab_data` como nombre, mantener el tipo **Gestionado** y hacer clic en **Crear**.

#### Subir el archivo `routes.csv`

1. En la barra lateral, seleccionar **+ Nuevo > Agregar o cargar datos**.
2. Elegir **Cargar archivos**.
3. Descargar el archivo [routes.csv](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/data/routes.csv) y hacer clic en **Examinar** para seleccionarlo.
4. Elegir como destino **`adb-dp750` > `default` > `lab_data`**.
5. Cuando termine la carga, volver a **Catálogo** y expandir **`adb-dp750` > `default` > `lab_data`** para comprobar que aparece `routes.csv`.

> **Nota:** No es necesario consultar ni cargar el CSV como tabla en este laboratorio. El objetivo es familiarizarse con la carga de archivos. Los datos se utilizarán en laboratorios posteriores.

![3](images/3.png)
---

## Importar el cuaderno de laboratorio

Una vez cargado el archivo de datos, importar el cuaderno a Databricks:

1. Hacer clic en **Espacio de trabajo** en la barra lateral izquierda.
2. Navegar a la carpeta deseada o crear una, por ejemplo, `Labs/01-explore-azure-databricks`.
3. Abrir el menú **⋮** de la carpeta (o hacer clic con el botón derecho) y seleccionar **Importar**.
4. Seleccionar **URL**, pegar la siguiente dirección y hacer clic en **Importar**:

   ```text
   https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/01-explore-azure-databricks.ipynb
   ```

5. Abrir el cuaderno importado y seleccionar **Computación sin servidor** en el selector de computación de la parte superior.

![4](images/4.png)
---

## Continuar en el cuaderno

Se han completado las tareas de exploración de la interfaz de usuario. A continuación, abrir **`01-explore-azure-databricks.ipynb`** y continuar con los ejercicios prácticos de programación.

**Antes de ejecutar cualquier celda, comprobar que está seleccionada la computación sin servidor.**
