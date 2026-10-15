## LABORATORIO 8

## Paso 1. Configurar la base de datos de muestra

Conéctese a su base de datos SQL Server o Azure SQL mediante SQL Server Management Studio (SSMS) o Visual Studio Code con la extensión SQL Server (mssql). Para su base de datos, seleccione maestro si aún no está seleccionado.

Crea una nueva base de datos para este ejercicio:

```sql
 CREATE DATABASE ProductCatalog;
 GO
```
Si creó la base de datos en un servidor SQL (no en una base de datos SQL de Azure), cambie a la nueva base de datos:

```sql
 USE ProductCatalog;
 GO
```
![1](images/createdb.png)
Crea las tablas para el catálogo de productos:

```sql
 -- Create Categories table
 CREATE TABLE dbo.Categories (
     CategoryID INT IDENTITY(1,1) PRIMARY KEY,
     CategoryName NVARCHAR(50) NOT NULL,
     Description NVARCHAR(200)
 );
    
 -- Create Products table
 CREATE TABLE dbo.Products (
     ProductID INT IDENTITY(1,1) PRIMARY KEY,
     ProductName NVARCHAR(100) NOT NULL,
     CategoryID INT NOT NULL,
     UnitPrice DECIMAL(10,2) NOT NULL,
     UnitsInStock INT NOT NULL DEFAULT 0,
     Discontinued BIT NOT NULL DEFAULT 0,
     CONSTRAINT FK_Products_Categories 
         FOREIGN KEY (CategoryID) REFERENCES dbo.Categories(CategoryID)
 );
 GO
    
 -- Create a view combining product and category information
 CREATE VIEW dbo.ProductCatalogView AS
 SELECT 
     p.ProductID,
     p.ProductName,
     c.CategoryName,
     p.UnitPrice,
     p.UnitsInStock,
     CASE 
         WHEN p.UnitsInStock = 0 THEN 'Out of Stock'
         WHEN p.UnitsInStock < 10 THEN 'Low Stock'
         ELSE 'Available'
     END AS StockStatus
 FROM dbo.Products p
 INNER JOIN dbo.Categories c ON p.CategoryID = c.CategoryID
 WHERE p.Discontinued = 0;
 GO
 ```
![2](IMAGES/2.png)
Insertar datos de muestra:

```sql
 -- Insert categories
 INSERT INTO dbo.Categories (CategoryName, Description) VALUES
 ('Electronics', 'Electronic devices and accessories'),
 ('Clothing', 'Apparel and fashion items'),
 ('Home & Garden', 'Products for home improvement');
    
 -- Insert products
 INSERT INTO dbo.Products (ProductName, CategoryID, UnitPrice, UnitsInStock) VALUES
 ('Wireless Headphones', 1, 79.99, 50),
 ('USB-C Cable', 1, 12.99, 200),
 ('Laptop Stand', 1, 45.00, 5),
 ('Cotton T-Shirt', 2, 24.99, 100),
 ('Running Shoes', 2, 89.99, 0),
 ('Garden Hose', 3, 34.99, 25);
 GO
 ```
![3](images/3.png)
Ahora tienes una base de datos con categorías, productos y una vista que los une.

## Paso 2. Instalar la CLI del generador de API de datos

La CLI de DAB le ayuda a crear y administrar archivos de configuración.

Abra una terminal o un símbolo del sistema.

Instale la CLI de Data API Builder usando .NETO:

código
 dotnet tool install --global Microsoft.DataApiBuilder
Verificați instalare:
![ejer4](images/4.png)
código
 dab --version
Debería ver el número de versión mostrado, confirmando que la CLI está instalada.
![ejer5](images/5.png)

## Paso 3. Crea la configuración inicial
Utilice la CLI de DAB para crear un archivo de configuración de referencia.

Crea un nuevo directorio para tu proyecto:

código
 mkdir product-catalog-api
 cd product-catalog-api
Inicialice un nuevo archivo de configuración:
![6](images/6.png)

código
 dab init --database-type mssql --connection-string "@env('DATABASE_CONNECTION_STRING')" --host-mode development
Este comando crea undab-config.json archivo con configuraciones básicas. La sintaxis significa@env() que DAB lee la cadena de conexión de una variable de entorno en tiempo de ejecución.
![7](images/7.png)
Abredab-config.json en tu editor. Deberías ver una estructura similar a:

código
 {
   "$schema": "https://github.com/Azure/data-api-builder/releases/latest/download/dab.draft.schema.json",
   "data-source": {
     "database-type": "mssql",
     "connection-string": "@env('DATABASE_CONNECTION_STRING')"
   },
   "runtime": {
     "rest": { "enabled": true, "path": "/api" },
     "graphql": { "enabled": true, "path": "/graphql" },
     "host": { "mode": "development" }
   },
   "entities": {}
 }
![8](images/8.png)

## Paso 4. Agregar entidades a las tablas

En la terminal o en un símbolo del sistema, agregue las tablas Categorías y Productos como entidades API.

Utilice la CLI para agregar la entidad Categorías:

código
 dab add Category --source dbo.Categories --permissions "anonymous:read"
Agregar entidad de producto con lectura anónima
![9](images/9.png)
código
 dab add Product --source dbo.Products --permissions "anonymous:read"
Agregar CRUD completo autenticado
![10](images/10.png)
código
 dab update Product --permissions "authenticated:*"
![11](images/11.png)
Ábredab-config.jsonlo para ver las entidades generadas (tu archivo puede verse ligeramente diferente según tu entorno):

código
 "entities": {
   "Category": {
     "source": { "object": "dbo.Categories", "type": "table" },
     "permissions": [
       { "role": "anonymous", "actions": ["read"] }
     ]
   },
   "Product": {
     "source": { "object": "dbo.Products", "type": "table" },
     "permissions": [
       { "role": "anonymous", "actions": ["read"] },
       { "role": "authenticated", "actions": ["*"] }
     ]
   }
 }

## Paso 5. Configurar asignaciones y relaciones de campos

Mejorar la entidad Producto con asignaciones de campos y una relación con la Categoría.

Editar dab-config.json para agregar asignaciones de campos a la entidad Producto. Reemplace la sección Entidad de producto con:

código
 "Product": {
   "source": { "object": "dbo.Products", "type": "table" },
   "mappings": {
     "ProductID": "id",
     "ProductName": "name",
     "UnitPrice": "price",
     "UnitsInStock": "stockQuantity",
     "Discontinued": "isDiscontinued"
   },
   "relationships": {
     "category": {
       "cardinality": "one",
       "target.entity": "Category",
       "source.fields": ["CategoryID"],
       "target.fields": ["CategoryID"]
     }
   },
   "permissions": [
     { "role": "anonymous", "actions": ["read"] },
     { "role": "authenticated", "actions": ["*"] }
   ]
 }

![12](images/12.png)
La sección cambia el nombre demappings las columnas de la base de datos a nombres más compatibles con API. Larelationships sección permite a los clientes GraphQL navegar desde un producto a su categoría.

Agregue la relación inversa a la entidad de Categoría, reemplazando la sección de entidad de Categoría existentedab-config.json con lo siguiente:

código
 "Category": {
   "source": { "object": "dbo.Categories", "type": "table" },
   "relationships": {
     "products": {
       "cardinality": "many",
       "target.entity": "Product",
       "source.fields": ["CategoryID"],
       "target.fields": ["CategoryID"]
     }
   },
   "permissions": [
     { "role": "anonymous", "actions": ["read"] }
   ]
 }
Guarde los cambios endab-config.json .
![13](images/13.png)

## Paso 6. Agregue la vista como entidad de solo lectura

Exponga ProductCatalogView para clientes que necesitan información combinada de producto y categoría.

Agregue la entidad de vista usando la CLI:

código
 dab add ProductCatalog --source dbo.ProductCatalogView --source.type view --source.key-fields "ProductID" --permissions "anonymous:read"
![14](images/14.png)
Verifique que la entidad se haya agregado correctamente endab-config.json:

código
 "ProductCatalog": {
   "source": {
     "object": "dbo.ProductCatalogView",
     "type": "view",
     "key-fields": ["ProductID"]
   },
   "graphql": { "operation": "query" },
   "permissions": [
     { "role": "anonymous", "actions": ["read"] }
   ]
 }
Lakey-fields propiedad es necesaria para las vistas porque DAB no puede detectar claves primarias automáticamente.

## Paso 7. Pruebe localmente

Ejecute Data API Builder localmente para verificar su configuración. El dab start comando inicia un servidor web local utilizando el .NET runtime y se conecta a su base de datos utilizando la cadena de conexión que usted proporciona.

Abra una terminal PowerShell o Bash. Los comandos restantes de esta sección deben ejecutarse en PowerShell o Bash (no en CMD). Si actualmente se encuentra en un mensaje de CMD, escriba y presione Enter para cambiar a PowerShell (observe que el mensaje cambia a ).pwshPS

Establezca la cadena de conexión de la base de datos como una variable de entorno. Utilice una de las dos opciones siguientes dependiendo de cómo se configuró su servidor SQL para la autenticación.



Concha de energía	$env:DATABASE_CONNECTION_STRING="Server=your-server.database.windows.net;Database=ProductCatalog;Authentication=Active Directory Default;TrustServerCertificate=true"

![ejer15](images/15.png)
Inicie Data API Builder:

código
 dab start
Abra un navegador y navegue http://localhost:5000/api/Product hasta para probar el punto final REST.
![16](images/16.png)

Debería ver una respuesta JSON con datos del producto utilizando los nombres de los campos asignados (id, nombre, precio, cantidad de acciones).

![17](images/17.png)

Navegue http://localhost:5000/graphql hasta para acceder al patio de juegos GraphQL.

![18](images/18.png)
Seleccione Crear documento para abrir una nueva pestaña de consulta. Pegue la siguiente consulta GraphQL y presione Ctrl+Alt+Enter (o seleccione el botón Ejecutar) para ejecutarla:

código
 query {
   products {
     items {
       id
       name
       price
       category {
         CategoryName
       }
     }
   }
 }

La respuesta incluye información del producto con el nombre de la categoría relacionada, lo que demuestra la relación configurada.

![19](images/19.png)

Regrese a la terminal y presioneCtrl+C para detener Data API Builder.