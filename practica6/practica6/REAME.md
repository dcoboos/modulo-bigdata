## PRÁCTICA 6

## EJERCICIO 1

### Paso 1. Creamos bbdd Azure SQL

#### En la parte superior izquierda de la página, selecciona + Crear un recurso. En la caja de Buscar en el Mercado, escribe y pulsa Enter. En los resultados de búsqueda, selecciona Azure SQL (publicado por Microsoft).Azure SQL
[Market Azure SQL](images/azureslqmarket.png)

#### Creamos el grupo de recurso
[Grupo recurso](images/rg1.png)

#### Y ahora creamos la base de datos. Primero hemos de asignar el grupo de recurso creado anteriormente y crear un servidor
![Servidor](images/servidorbbdd.png)

#### Creación base de datos
![Creación bbdd](images/createbbdd.png)
![Network](images/createbbddnetwork.png)
![Security](images/createbbddsecurity.png)
![Aditional](images/createbbddadditionalsettings.png)

### Paso 2. Crea las tablas de la base de datos y añade datos de muestra

#### En el menú a la izquierda de la página de la base de datos, selecciona Editor de consultas (vista previa). En el panel de inicio de sesión, selecciona la pestaña de autenticación SQL, introduce el usuario de usuario y la contraseña de administrador del servidor que creaste antes, y luego selecciona Conectar.

[Iniciar sesion](images/login.png)

#### El editor de consultas es donde escribirás y ejecutarás comandos SQL. Selecciona + Nueva consulta para abrir una pestaña de consulta en blanco. En la pestaña de consulta, pega el siguiente código SQL. Esto crea una tabla de fabricantes (las empresas que fabrican vehículos) y una tabla de vehículos (los coches que vende el concesionario).

SQL
 CREATE TABLE Manufacturer
 (
     ManufacturerID   INT          PRIMARY KEY,
     ManufacturerName NVARCHAR(50) NOT NULL,
     Country          NVARCHAR(50)
 );

 CREATE TABLE Vehicle
 (
     VehicleID      INT            PRIMARY KEY,
     ModelName      NVARCHAR(50)   NOT NULL,
     ManufacturerID INT            NOT NULL,
     ModelYear      INT,
     BodyType       NVARCHAR(30),
     ListPrice      DECIMAL(10, 2),
     FOREIGN KEY (ManufacturerID) REFERENCES Manufacturer(ManufacturerID)
 );

![Query 1](images/query1.png)

#### Sustituye todo el SQL en la pestaña de consultas por el siguiente código, que añade ejemplos de fabricantes y vehículos. Luego selecciona ▷ Correr.

SQL
 INSERT INTO Manufacturer (ManufacturerID, ManufacturerName, Country) VALUES
 (1, 'Toyota',        'Japan'),
 (2, 'Ford',          'United States'),
 (3, 'Volkswagen',    'Germany'),
 (4, 'Hyundai',       'South Korea');

 INSERT INTO Vehicle (VehicleID, ModelName, ManufacturerID, ModelYear, BodyType, ListPrice) VALUES
 (101, 'Corolla',     1, 2024, 'Sedan',      24500.00),
 (102, 'RAV4',        1, 2024, 'SUV',        31200.00),
 (103, 'F-150',       2, 2023, 'Pickup',     38900.00),
 (104, 'Mustang',     2, 2024, 'Coupe',      42500.00),
 (105, 'Golf',        3, 2023, 'Hatchback',  27800.00),
 (106, 'Tiguan',      3, 2024, 'SUV',        33400.00),
 (107, 'Elantra',     4, 2024, 'Sedan',      22300.00),
 (108, 'Tucson',      4, 2023, 'SUV',        29600.00);

![Inserts ](images/insertsTables.png)

#### Sustituye todo el SQL en la pestaña de consultas por el siguiente código y selecciona ▷ Ejecutar. Esto devuelve cada columna y cada fila de la tabla de Vehículos.
![Consulta1](images/consulta1.png)

#### Sustituye la consulta por el siguiente código y selecciona ▷ Ejecutar. Esto solo devuelve columnas específicas, por lo que los resultados son más fáciles de leer.
![Consulta2](images/consulta2.png)

#### Ahora prueba a filtrar los datos. Sustituye la consulta por el siguiente código y selecciona ▷ Ejecutar. La cláusula DÓNDE solo devuelve los vehículos que cuestan menos de 30.000 dólares, y ORDER BY los clasifica de más baratos a más caros.
![Consulta3](images/consulta3.png)

#### Por último, prueba una consulta que combine datos de ambas tablas. Sustituye la consulta por el siguiente código y selecciona ▷ Ejecutar.
![Consulta4](images/consulta4.png)

### Paso 3. Limpieza

#### Ahora borramos el grupo de recursos
![Borrado](images/borrado.png)

## EJERCICIO 2

### Paso 1. Creamos el recurso de Storage Account y el grupo de recurso
![SA](images/crearSA.png)
![RG](images/dp900rg.png)
![Basics](images/basicssa.png)
![Advanced](images/avanzadosa.png)
![Data Protection](images/dataprotection.png)

#### Le damos a create.

### Paso 2

#### Guardamos un archivo json que utilizaremos después.
![JSON](images/json.png)
#### En la página del portal de Azure para tu contenedor de almacenamiento, en el lado izquierdo, en la sección de almacenamiento de datos, selecciona Contenedores.

#### En la página de Contenedores, selecciona + Añadir contenedor. En el panel de contenedor Nuevo, introduce el nombre .data

#### Ten en cuenta que el nivel de acceso Anónimo se establece automáticamente como Privado (sin acceso anónimo) y no se puede cambiar, porque el acceso anónimo está deshabilitado por defecto en la cuenta de almacenamiento. Selecciona Crear.
![Data](images/creardata.png)

#### En el panel de la izquierda, en la sección superior, selecciona Navegador de almacenamiento. Esta página ofrece una interfaz basada en el navegador que puedes usar para trabajar con los datos de tu cuenta de almacenamiento.

#### En la página del navegador de almacenamiento, selecciona contenedores de Blob y verifica que tu contenedor de datos esté listado.

#### Selecciona el contenedor de datos y observa que está vacío.
![Storage Browser](images/storagebrowser.png)

#### Seleccione + Añadir directorio y lea la información sobre carpetas antes de crear un nuevo directorio llamado .products

#### En el navegador de almacenamiento, comprueba que la vista actual muestre el contenido de la carpeta products que acabas de crear; observa que las "migas de pan" en la parte superior de la página reflejan la ruta de los contenedores Blob > datos > productos.
![Add Directory](images/adddirectory.png)

#### En las migas de pan, selecciona datos para cambiar al contenedor de datos y ten en cuenta que no contiene una carpeta llamada productos.

#### Las carpetas en el almacenamiento de blob son virtuales y solo existen como parte de la ruta de un blob. Como la carpeta productos no contenía blobs, ¡realmente no está ahí!

#### Usa el botón ⤒ Subir para abrir el panel de Subida de blob.

#### En el panel de subir blob, selecciona el archivo product1.json que guardaste en tu ordenador local anteriormente. Luego, en la sección Avanzada, en el cuadro Subir a la carpeta, entra y selecciona el botón Subir.product_data
![Añadir json](images/añadirjson.png)
![Enseñar product data](images/enseñarproductdata.png)

### Paso 3. Explore Azure Data Lake Storage Gen2

#### El soporte para Azure Data Lake Store Gen2 te permite usar carpetas jerárquicas para organizar y gestionar el acceso a blobs. También te permite usar almacenamiento en blob de Azure para alojar sistemas de archivos distribuidos para plataformas comunes de análisis de big data.

#### Descarga el archivo JSON product2.json y guárdalo en tu ordenador en la misma carpeta donde descargaste product1.json antes; luego lo subirás al almacenamiento de blobs.https://aka.ms/product2.json
![Product2](images/product2json.png)

#### En la página del portal de Azure para tu cuenta de almacenamiento, a la izquierda, desplázate hacia abajo hasta la sección de Configuración y selecciona actualización Data Lake Gen2.

#### En la página de actualización de Data Lake Gen2, amplía y completa cada paso para actualizar tu cuenta de almacenamiento y habilitar el espacio de nombres jerárquico y dar soporte a Azure Data Lake Storage Gen. Esto puede llevar algo de tiempo.
![DataLakeUpgrade](images/datalakeupgrade.png)
![datelakevrificado](images/datalakeupgrade.png)

#### Cuando la actualización esté completa, en el panel de la izquierda, en la sección superior, selecciona Navegador de almacenamiento y vuelve a la raíz del contenedor de blob de datos, que aún contiene la carpeta product_data.

#### Selecciona la carpeta product_data y comprueba que aún contiene el archivo product1.json que subiste anteriormente.

#### Usa el botón ⤒ Subir para abrir el panel de Subida de blob.

#### En el panel de subir blob, selecciona el archivo product2.json que guardaste en tu ordenador local. Luego selecciona el botón Subir.

#### Cierra el panel de Subidas de blob si sigue abierto y comprueba que una carpeta de product_data ahora contiene el archivo product2.json.

![subirJSON2](images/subirjson2.png)

#### En el lado izquierdo, en la sección de almacenamiento de datos, selecciona Contenedores.

#### Abre el contenedor de datos y verifica que la carpeta product_data que creaste esté lista.

#### Selecciona el icono de ‧‧‧ en el extremo derecho de la carpeta y ten en cuenta que con el espacio de nombres jerárquico activado, puedes realizar tareas de configuración a nivel de carpeta; incluyendo renombrar carpetas y establecer permisos (Gestionar ACL).
![validar ACL](images/permisosACL.png)

### Paso 4. Explorar Azure Files

#### En la página del portal de Azure para tu cuenta de almacenamiento, en el lado izquierdo, en la sección de almacenamiento de datos, selecciona Clásicos compartidos de archivos.

#### En la página de compartición de archivos Clásica, selecciona + Compartir archivos Clásica. En la pestaña Básicos, introduce el nombre y deja el nivel de acceso en Transacciones optimizadas.files
![files](images/creationfilesbasics.png)

#### Selecciona Siguiente: Copia de seguridad > y desmarca la casilla Habilitar copia de seguridad para desactivar la copia de seguridad. Luego selecciona Revisar + crear, y en la pestaña Revisar + crear, selecciona Crear.
![filesbackup](images/filesbackup.png)

#### Cuando se haya creado el recurso compartido de archivos, vuelve a la página de compartición de archivos Clásico y abre tu nuevo recurso compartido.

#### En la parte superior de la página, selecciona Conectar. Luego, en el panel Conectar, ten en cuenta que hay pestañas para sistemas operativos comunes (Windows, Linux y macOS) que contienen scripts que puedes ejecutar para conectarte a la carpeta compartida desde un ordenador cliente.
![Conectar azure files](images/connectazurefiles.png)

## EJERCICIO 3

### Paso 1. Create a Cosmos DB account

#### En el portal de Azure, selecciona + Crear un recurso en la esquina superior izquierda y busca . En los resultados, selecciona Azure Cosmos DB y selecciona Crear.Azure Cosmos DB
![Market CosmosDB](images/marketCosmosDB.png)

#### En la base de datos Azure Cosmos para NoSQL, selecciona Crear.

#### Introduce los siguientes datos y luego selecciona Revisar + crear:

Tipo de carga de trabajo: Aprendizaje
Suscripción: Si usas un sandbox, selecciona Suscripción de Concierge. Si no, selecciona tu suscripción a Azure.
Grupo de recursos: Si usas un sandbox, selecciona el grupo de recursos existente (que tendrá un nombre como learn-xxxx...). Si no, crea un nuevo grupo de recursos con un nombre que elijas.
Nombre de cuenta: Introduce un nombre único
Zonas de disponibilidad: Enable(Para elegir nuestras zonas disponibles)
Ubicación: Elige cualquier ubicación recomendada
Modo de capacidad: Rendimiento provisionado
Solicitar Descuento de nivel gratuito: Seleccionar Solicitar si está disponible
Límite total de rendimiento de la cuenta: No seleccionado
![Basics Cosmos](images/basicsCosmosDB.png)

#### Cuando la configuración haya sido validada, seleccione Crear

#### En la página del Explorador de Datos, selecciona Iniciar inicio rápido.
![Inicio Cosmos](images/iniciocosmos.png)

#### En el panel de Nuevo Contenedor, revisa la configuración pre-rellenada de la base de datos de ejemplo (una base de datos llamada SampleDB, un contenedor llamado SampleContainer y una clave de partición de /categoryId) y luego selecciona OK. Un breve tutorial guiado puede aparecer junto al panel; puedes seguirlo paso a paso con Siguiente o simplemente seleccionar OK para continuar.
![cosmoscontainer](images/cosmoscontainer.png)

### Paso 2. Visualizar y crear elementos
#### En la página del Explorador de Datos, amplía la base de datos de SampleDB y el contenedor SampleContainer, y selecciona Elementos para ver una lista de elementos en el contenedor. Los elementos representan datos de productos, cada uno con un id único y otras propiedades. Selecciona cualquier elemento para ver una representación JSON de sus datos en el panel de la derecha.

#### En la parte superior de la página, selecciona Nuevo elemento para crear un nuevo elemento en blanco.

#### Modifica el JSON del nuevo elemento de la siguiente manera y luego selecciona Guardar.
![crearnuevoitemcosmos](images/crearnuevoitemcosmos.png)

#### En la página del Explorador de Datos, selecciona el icono de Nueva consulta SQL.En el editor de consultas SQL, revisa la consulta predeterminada () y utiliza el botón Ejecutar Consulta para ejecutarla.SELECT * FROM c
![Consulta1](images/consulta1cosmos.png)

#### Modifica la consulta de la siguiente manera:

SQL
SELECT *
FROM c
WHERE CONTAINS(c.name,"Helmet")

#### Utiliza el botón Ejecutar Consulta para ejecutar la consulta revisada y revisar los resultados, que incluye entidades JSON para cualquier elemento cuyo campo de nombre contenga el texto "Casco".
![Consulta 2](images/consulta2cosmos.png)
