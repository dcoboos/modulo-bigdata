## LABORATORIO 5

### PASO 1. Provision an Azure SQL Database

#### Inicie sesión en el portal de Azure . Navegue a la página de Azure SQL , en el menú de recursos expanda Base de datos de Azure SQL y luego seleccione Bases de datos SQL . Seleccione + Crear y seleccione Base de datos SQL .

![Create SQL](images/createSQLr.png)

### PASO 2. Crear tablas de ejemplo

### Conéctese a la base de datos y cree tablas de ejemplo con datos confidenciales. Abra Visual Studio Code y conéctese a su base de datos Azure SQL mediante la extensión SQL Server. Abra una nueva ventana de consulta y ejecute el siguiente script para crear las tablas de ejemplo:
![Insert tables](images/inserttables.png)

### Paso 3. Implementar enmascaramiento dinámico de datos

#### El enmascaramiento dinámico de datos oculta los datos confidenciales a los usuarios no privilegiados, enmascarándolos en los resultados de las consultas. Agregue máscaras a la Employeestabla para proteger las columnas sensibles:
![Mask employees](images/maskemployees.png)

#### Añade máscaras a la Customerstabla:

![Mask Customers](images/maskcustomers.png)

#### Cree un usuario de prueba sin permiso UNMASK y verifique que el enmascaramiento funcione:

***Observe que al ejecutarlo como MaskedViewer, el número de seguro social (SSN) se muestra como XXX-XX-6789, el correo electrónico como sXXX@XXXX.comy el salario muestra un valor aleatorio. Como administrador, usted ve los datos reales.***
![selectmask](images/createusermask.png)

### Paso 4. Implementar seguridad a nivel de fila

#### La seguridad a nivel de fila (RLS, por sus siglas en inglés) permite controlar el acceso a las filas de una tabla de base de datos en función de las características del usuario que ejecuta una consulta.

1. Crear usuarios que representen a los representantes de ventas de diferentes regiones:
![RLS1](images/rls1.png)
2. Cree un esquema de seguridad y una función predicado que filtre las filas en función de la región del usuario:
![RLS2](images/rls2.png)
3. Cree una política de seguridad que aplique la función de filtro a la tabla Clientes:
![RLS3](images/rls3.png)
4. Pruebe la seguridad a nivel de fila realizando consultas como diferentes usuarios:
![Consulta RLS](images/consultarls.png)