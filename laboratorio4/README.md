## LABORATORIO 4

### Paso 1. Aprovisionar una base de datos Azure SQL

#### Inicie sesión en el portal de Azure . Navegue a la página de Azure SQL , en el menú de recursos expanda Base de datos de Azure SQL y luego seleccione Bases de datos SQL . Seleccione + Crear y seleccione Base de datos SQL . Rellene la información requerida en la página Crear base de datos SQL :
![Creacion Basics](images/creacionSQLbasics.png)
![Creación Server](images/creacionserverSQL.png)

#### Seleccione Siguiente: Redes y configure los siguientes ajustes:
![Networking](images/creacionNetworking.png)

#### Seleccione Siguiente: Seguridad y, a continuación, seleccione Siguiente: Configuración adicional . En la página de Configuración adicional , seleccione "Usar datos existentes" como "Muestra" para crear la base de datos de muestra de AdventureWorksLT.
![Datos adicionales](images/datosadicionales.png)

#### Seleccione Revisar + crear , revise la configuración y, a continuación, seleccione Crear .
![Creación completada bbdd](images/creacioncompletadabbdd.png)

### Paso 2. Configurar Visual Studio Code con GitHub Copilot

#### Abre Visual Studio Code en tu ordenador.
#### Seleccione el icono Extensiones en la barra de actividad (o pulse Ctrl+Mayús+X ).
#### Busque e instale las siguientes extensiones:

#### Chat de GitHub Copilot (por GitHub)
![ChatGithub Copilot](images/chatgithubcopilot.png)
#### SQL Server (mssql) (de Microsoft)
![MSSQL](images/extensionmssql.png)

#### Tras la instalación, seleccione el icono de Cuentas en la barra de actividad.
#### Selecciona Iniciar sesión para usar GitHub Copilot e inicia sesión con tu cuenta de GitHub que tenga acceso a Copilot.
#### Verifique que el icono de Copiloto aparezca en la barra de estado, lo que indica que Copiloto está activo.
![GitHub VS](images/iniciarsesiongithibVS.png)

### Paso 3. Conéctese a la base de datos Azure SQL.

#### En Visual Studio Code, seleccione el icono de SQL Server en la barra de actividad.
#### Seleccione Agregar conexión e ingrese los siguientes detalles de conexión:
![ConexionSQLVS](images/conexionSQLServerVS.png)
![Verificar Conexion](images/verificacionSQLConexion.png)

### Paso 4. Crea un archivo de instrucciones personalizado para Copilot.

#### Los archivos de instrucciones personalizados guían a Copilot para generar código que cumpla con los estándares de tu equipo. Crea un archivo de instrucciones para el desarrollo en T-SQL.

#### En Visual Studio Code, abre la carpeta donde quieras guardar tu proyecto de base de datos (o crea una nueva carpeta). Crea una nueva carpeta con ese nombre .github en la raíz de tu proyecto. Crea un nuevo archivo con el nombre especificado copilot-instructions.mddentro de la .githubcarpeta.
#### Agregue el siguiente contenido al archivo de instrucciones:
![imagespaso4](images/imagespaso4.png)

### Paso 5. Utilice Copilot para generar un procedimiento almacenado.

#### Ahora, utilice GitHub Copilot para generar un procedimiento almacenado siguiendo sus directrices personalizadas.

#### En Visual Studio Code, crea un nuevo archivo llamado usp_GetCustomerOrderSummary.sql.
#### Abra el panel de Copilot Chat pulsando Ctrl+Alt+I (o seleccionando el icono de Copilot Chat).
#### Asegúrese de que el modo esté configurado en "Preguntar" en la parte inferior izquierda del panel de chat del copiloto.
![procedimientoalmacenado](images/procedimientoalmacenado.png)

### Paso 6. Utilice Copilot para crear una vista que satisfaga las necesidades de su aplicación.

#### Crea un nuevo archivo llamado vw_ProductSalesAnalysis.sql.
#### En el panel de chat del copiloto, introduzca la siguiente indicación:

código
 Create a view named vw_ProductSalesAnalysis that shows:
 - Product name and category
 - Total quantity sold
 - Total revenue
 - Average sale price
 - Number of orders containing this product
    
 Use the SalesLT schema tables and follow the T-SQL guidelines.
![Crear Vista](images/crearVistaGithub.png)

### Paso 7. Utilice Copilot para explicar el código existente.

#### En el panel de conexión de SQL Server , expanda Vistas debajo de su base de datos. Haz clic con el botón derecho SalesLT.vGetAllCategoriesy selecciona Crear script . Seleccione todo el código de la vista en el editor. Abre el chat de Copilot y escribe:
código
 Explain what this view does and how the recursive CTE works

![ExplicacionVista](images/explicacionvista.png)

### Paso 8. Utilice Copilot para obtener sugerencias de optimización de consultas.

Pídele a Copilot que te ayude a optimizar una consulta.

Crea un nuevo archivo llamado query_optimization.sql.
Escriba o pegue la siguiente consulta:

SQL
 SELECT *
 FROM SalesLT.SalesOrderHeader h, SalesLT.SalesOrderDetail d, SalesLT.Product p
 WHERE h.SalesOrderID = d.SalesOrderID
 AND d.ProductID = p.ProductID
 AND h.OrderDate > '2008-01-01'
Seleccione la consulta y abra el chat de Copilot.
Escriba la siguiente indicación:

código
 Review this query and suggest optimizations following best practices. Explain each improvement.
Revisa las sugerencias de Copilot, que deben incluir:
Conversión a la sintaxis ANSI JOIN explícita
Reemplazar SELECT * con nombres de columna específicos
Agregar prefijos de esquema
Posible adición de índices
![explicacion](images/explicacionSQL.png)