## PRACTICA 11. 

## **Ejemplo de un Kimball en SQL Server 2025**

## Paso 1. Escenario

Una pequeña tienda vende tres productos y quiere analizar:

- ¿Cuántas unidades se han vendido?
- ¿Cuánto dinero se ha facturado?
- ¿Qué producto genera más ventas?

Construiremos un Data Mart con **dos dimensiones y una tabla de hechos**.

```
Stage_Ventas
    |
    v
ETL con SQL (transformación y carga)
    |
    v
Data Mart de Ventas (Star Schema)
    |-- DimProducto
    |-- DimFecha
    `-- FactVentas
```
## 2. Crear la base de datos

```sql
CREATE DATABASE KimballTienda;
GO

USE KimballTienda;
GO
```
![k1](images/kimball1.png)

## 3. Crear Stage: recibir los datos

La tabla `Stage_Ventas` simula los datos procedentes de la aplicación de ventas.

```sql
CREATE TABLE Stage_Ventas (
    VentaID INT PRIMARY KEY,
    Fecha DATE,
    ProductoID INT,
    Producto NVARCHAR(50),
    Cantidad INT,
    Precio DECIMAL(10,2)
);

INSERT INTO Stage_Ventas VALUES
(1, '2026-10-01', 101, 'Teclado', 2, 25.00),
(2, '2026-10-01', 102, 'Ratón', 3, 15.00),
(3, '2026-10-02', 101, 'Teclado', 1, 25.00),
(4, '2026-10-02', 103, 'Monitor', 2, 150.00);

SELECT * FROM Stage_Ventas;
```

**Resultado de `Stage_Ventas`:**

| VentaID | Fecha | ProductoID | Producto | Cantidad | Precio |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-01 | 101 | Teclado | 2 | 25.00 |
| 2 | 2026-10-01 | 102 | Ratón | 3 | 15.00 |
| 3 | 2026-10-02 | 101 | Teclado | 1 | 25.00 |
| 4 | 2026-10-02 | 103 | Monitor | 2 | 150.00 |

Todavía no tenemos un modelo dimensional: solo hemos recibido los datos.
![k2](images/kimball2.png)

## 4. Crear las dimensiones

Las dimensiones contienen atributos descriptivos para analizar los hechos.

### 4.1. DimProducto

```sql
CREATE TABLE DimProducto (
    ProductoKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductoID INT,
    Producto NVARCHAR(50)
);

INSERT INTO DimProducto (ProductoID, Producto)
SELECT DISTINCT ProductoID, Producto
FROM Stage_Ventas;

SELECT * FROM DimProducto;
```
![k3](images/kimball3.png)
**Resultado ilustrativo** (los valores generados por `IDENTITY` pueden variar de orden):

| ProductoKey | ProductoID | Producto |
| --- | --- | --- |
| 1 | 101 | Teclado |
| 2 | 102 | Ratón |
| 3 | 103 | Monitor |

`ProductoKey` es una **surrogate key** (clave sustituta generada para el Data Warehouse); `ProductoID` es la clave de negocio procedente del sistema de origen.

### 4.2. DimFecha

Para simplificar usamos fechas de tipo `DATE` como claves. En proyectos reales es habitual utilizar una clave entera `YYYYMMDD` e incluir atributos del calendario.

```sql
CREATE TABLE DimFecha (
    FechaKey DATE PRIMARY KEY
);

INSERT INTO DimFecha (FechaKey)
SELECT DISTINCT Fecha
FROM Stage_Ventas;

SELECT * FROM DimFecha;
```
![k4](images/kimball4.png)
## 5. Crear la tabla de hechos FactVentas

La tabla de hechos almacena medidas de negocio:

- `Cantidad`: unidades vendidas.
- `Importe`: dinero facturado.

La **granularidad (*grain*)** es una fila por cada venta registrada en `Stage_Ventas`.

```sql
CREATE TABLE FactVentas (
    VentaID INT PRIMARY KEY,
    FechaKey DATE NOT NULL,
    ProductoKey INT NOT NULL,
    Cantidad INT,
    Importe DECIMAL(12,2),

    FOREIGN KEY (FechaKey)
        REFERENCES DimFecha(FechaKey),

    FOREIGN KEY (ProductoKey)
        REFERENCES DimProducto(ProductoKey)
);
```
![k5](images/kimball5.png)
## 6. Ejecutar el ETL: Stage → Data Mart

Leemos los datos de `Stage_Ventas`, buscamos las claves de las dimensiones, calculamos el importe e insertamos los resultados en la tabla de hechos.

```sql
INSERT INTO FactVentas
    (VentaID, FechaKey, ProductoKey, Cantidad, Importe)
SELECT
    s.VentaID,
    f.FechaKey,
    p.ProductoKey,
    s.Cantidad,
    s.Cantidad * s.Precio
FROM Stage_Ventas AS s
INNER JOIN DimProducto AS p
    ON s.ProductoID = p.ProductoID
INNER JOIN DimFecha AS f
    ON s.Fecha = f.FechaKey;
```
![k6](images/kimball6.png)
**¿Qué hace este ETL?**

1. Lee los registros desde Stage.
2. Busca la clave sustituta `ProductoKey` de cada producto.
3. Asocia cada venta con la fecha correspondiente.
4. Calcula `Importe = Cantidad × Precio`.
5. Inserta los resultados en `FactVentas`.

**Observación:** se realiza una transformación ETL sin crear tablas intermedias adicionales.

## 7. Consultar nuestro Data Mart

Calculamos las ventas por producto:

```sql
SELECT
    p.Producto,
    SUM(f.Cantidad) AS UnidadesVendidas,
    SUM(f.Importe) AS TotalVentas
FROM FactVentas AS f
INNER JOIN DimProducto AS p
    ON f.ProductoKey = p.ProductoKey
GROUP BY p.Producto
ORDER BY TotalVentas DESC;
```
![k7](images/kimball7.png)

### Ventas totales por producto

## 8. ¿Qué hemos aprendido de Kimball?

| Elemento | Objeto SQL Server | Función |
| --- | --- | --- |
| Stage | `Stage_Ventas` | Recibir los datos originales |
| Dimensión | `DimProducto` | Describir productos |
| Dimensión | `DimFecha` | Organizar las fechas |
| Hechos | `FactVentas` | Registrar cantidades e importes |
| ETL | `INSERT INTO ... SELECT` | Transformar y cargar los datos |
| Data Mart | Conjunto de dimensiones y hechos | Facilitar el análisis |


## **Ejemplo de un Data Vault en SQL Server 2025**

## PASO 1. Preparar SQL Server

Abre **SQL Server Management Studio (SSMS)**, conéctate a tu instancia de SQL Server 2025 y ejecuta los bloques en orden. El siguiente bloque crea una base de datos de práctica. Ejecuta el ejercicio en una instancia de laboratorio.

```sql
USE master;
GO

IF DB_ID(N'PracticaDataVault') IS NULL
    CREATE DATABASE PracticaDataVault;
GO

USE PracticaDataVault;
GO
```
![1](images/createdatabase.png)

## PASO 2. Stage: recibir los datos originales

Creamos una tabla que simula los datos que llegan de una aplicación de ventas. `FechaCarga` y `RecordSource` ayudan a rastrear cuándo llegaron los registros y de qué sistema proceden.

```sql
CREATE TABLE dbo.Stage_Ventas (
    VentaID       INT NOT NULL PRIMARY KEY,
    ClienteID     VARCHAR(10) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    ProductoID    VARCHAR(10) NOT NULL,
    ProductoNombre NVARCHAR(100) NOT NULL,
    FechaVenta    DATE NOT NULL,
    Cantidad      INT NOT NULL,
    FechaCarga    DATETIME2(0) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL
);
GO

INSERT INTO dbo.Stage_Ventas
    (VentaID, ClienteID, ClienteNombre, ProductoID,
     ProductoNombre, FechaVenta, Cantidad, FechaCarga, RecordSource)
VALUES
    (1, 'C01', N'Ana García', 'P01', N'Teclado', '2026-10-01', 2, '2026-10-13T09:00:00', 'TIENDA'),
    (2, 'C02', N'Luis Pérez', 'P02', N'Ratón',   '2026-10-01', 1, '2026-10-13T09:00:00', 'TIENDA'),
    (3, 'C01', N'Ana García', 'P02', N'Ratón',   '2026-10-02', 3, '2026-10-13T09:00:00', 'TIENDA');
GO

SELECT * FROM dbo.Stage_Ventas ORDER BY VentaID;
```
![stageventas](images/createtableStageVentas.png)

## PASO 3. Raw Vault: crear los Hubs

Un **Hub** guarda las *claves de negocio únicas* de una entidad. No almacena el nombre descriptivo, que puede cambiar; ese dato irá en un Satellite.

```sql
CREATE TABLE dbo.Hub_Cliente (
    HubClienteKey INT IDENTITY(1,1) PRIMARY KEY,
    ClienteID     VARCHAR(10) NOT NULL UNIQUE,
    FechaCarga    DATETIME2(0) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL
);

CREATE TABLE dbo.Hub_Producto (
    HubProductoKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductoID     VARCHAR(10) NOT NULL UNIQUE,
    FechaCarga     DATETIME2(0) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL
);
GO
```

Insertamos una fila por clave de negocio. `ROW_NUMBER()` selecciona un registro estable por clave si aparece varias veces en Stage.

```sql
WITH Clientes AS (
    SELECT ClienteID, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ClienteID
               ORDER BY FechaCarga, VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Hub_Cliente (ClienteID, FechaCarga, RecordSource)
SELECT ClienteID, FechaCarga, RecordSource
FROM Clientes WHERE rn = 1;

WITH Productos AS (
    SELECT ProductoID, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ProductoID
               ORDER BY FechaCarga, VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Hub_Producto (ProductoID, FechaCarga, RecordSource)
SELECT ProductoID, FechaCarga, RecordSource
FROM Productos WHERE rn = 1;

SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
```
![hubs](images/crecionHubs.png)

## PASO 4. Raw Vault: crear los Satellites descriptivos

Un **Satellite** conserva atributos y sus versiones a lo largo del tiempo. Usaremos una clave primaria formada por la clave del Hub y `FechaCarga`. Para simplificar, cada cambio se registra con una marca temporal diferente.

```sql
CREATE TABLE dbo.Sat_Cliente (
    HubClienteKey INT NOT NULL,
    FechaCarga    DATETIME2(0) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Cliente PRIMARY KEY (HubClienteKey, FechaCarga),
    CONSTRAINT FK_Sat_Cliente_Hub FOREIGN KEY (HubClienteKey)
        REFERENCES dbo.Hub_Cliente(HubClienteKey)
);

CREATE TABLE dbo.Sat_Producto (
    HubProductoKey INT NOT NULL,
    FechaCarga     DATETIME2(0) NOT NULL,
    ProductoNombre NVARCHAR(100) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Producto PRIMARY KEY (HubProductoKey, FechaCarga),
    CONSTRAINT FK_Sat_Producto_Hub FOREIGN KEY (HubProductoKey)
        REFERENCES dbo.Hub_Producto(HubProductoKey)
);
GO
```

Cargamos las descripciones sin duplicar las observaciones repetidas de Stage:

```sql
WITH Clientes AS (
    SELECT ClienteID, ClienteNombre, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ClienteID, FechaCarga
               ORDER BY VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT h.HubClienteKey, c.FechaCarga, c.ClienteNombre, c.RecordSource
FROM Clientes AS c
JOIN dbo.Hub_Cliente AS h ON h.ClienteID = c.ClienteID
WHERE c.rn = 1;

WITH Productos AS (
    SELECT ProductoID, ProductoNombre, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ProductoID, FechaCarga
               ORDER BY VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Sat_Producto
    (HubProductoKey, FechaCarga, ProductoNombre, RecordSource)
SELECT h.HubProductoKey, p.FechaCarga, p.ProductoNombre, p.RecordSource
FROM Productos AS p
JOIN dbo.Hub_Producto AS h ON h.ProductoID = p.ProductoID
WHERE p.rn = 1;

SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
```
![satelitte](images/creacionsatelitte.png)

## PASO 5. Raw Vault: crear el Link y el Satellite de ventas

Un **Link** registra relaciones entre Hubs. Aquí también guardamos `VentaID` porque identifica el evento de negocio. `Sat_Venta` almacena atributos que describen ese evento.

```sql
CREATE TABLE dbo.Link_Venta (
    LinkVentaKey   INT IDENTITY(1,1) PRIMARY KEY,
    VentaID        INT NOT NULL UNIQUE,
    HubClienteKey  INT NOT NULL,
    HubProductoKey INT NOT NULL,
    FechaCarga     DATETIME2(0) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL,
    CONSTRAINT FK_Link_Cliente FOREIGN KEY (HubClienteKey)
        REFERENCES dbo.Hub_Cliente(HubClienteKey),
    CONSTRAINT FK_Link_Producto FOREIGN KEY (HubProductoKey)
        REFERENCES dbo.Hub_Producto(HubProductoKey)
);

CREATE TABLE dbo.Sat_Venta (
    LinkVentaKey INT NOT NULL,
    FechaCarga   DATETIME2(0) NOT NULL,
    FechaVenta   DATE NOT NULL,
    Cantidad     INT NOT NULL,
    RecordSource VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Venta PRIMARY KEY (LinkVentaKey, FechaCarga),
    CONSTRAINT FK_Sat_Venta_Link FOREIGN KEY (LinkVentaKey)
        REFERENCES dbo.Link_Venta(LinkVentaKey),
    CONSTRAINT CK_Sat_Venta_Cantidad CHECK (Cantidad > 0)
);
GO

INSERT INTO dbo.Link_Venta
    (VentaID, HubClienteKey, HubProductoKey, FechaCarga, RecordSource)
SELECT s.VentaID, c.HubClienteKey, p.HubProductoKey,
       s.FechaCarga, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Cliente AS c ON s.ClienteID = c.ClienteID
JOIN dbo.Hub_Producto AS p ON s.ProductoID = p.ProductoID;

INSERT INTO dbo.Sat_Venta
    (LinkVentaKey, FechaCarga, FechaVenta, Cantidad, RecordSource)
SELECT l.LinkVentaKey, s.FechaCarga, s.FechaVenta,
       s.Cantidad, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Link_Venta AS l ON s.VentaID = l.VentaID;

SELECT * FROM dbo.Link_Venta;
SELECT * FROM dbo.Sat_Venta;
```
![link](images/link.png)

## PASO 6. Simular un cambio y conservar el histórico

Supongamos que el sistema comunica que el nombre de la clienta C01 ha cambiado. En vez de sobrescribir el nombre anterior, añadimos una nueva versión en su Satellite:

```sql
INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT HubClienteKey,
       '2026-10-14T10:00:00',
       N'Ana G. García',
       'TIENDA'
FROM dbo.Hub_Cliente
WHERE ClienteID = 'C01';

SELECT h.ClienteID, s.ClienteNombre, s.FechaCarga
FROM dbo.Hub_Cliente AS h
JOIN dbo.Sat_Cliente AS s ON h.HubClienteKey = s.HubClienteKey
WHERE h.ClienteID = 'C01'
ORDER BY s.FechaCarga;
```

**Resultado esperado:** dos versiones del nombre para C01: `Ana García` y `Ana G. García`.

En una carga real, antes de insertar otra versión comprobaríamos que el valor ha cambiado y aplicaríamos controles de calidad y deduplicación.

![ejer](images/modificacionsaelite.png)

## PASO 7. Business Vault: obtener el nombre vigente

El **Business Vault** incorpora reglas de negocio, cálculos y estructuras que simplifican las consultas. Para este laboratorio utilizamos una vista con `ROW_NUMBER()` que selecciona la última versión de cada cliente. La vista no copia los datos; consulta los Satellites existentes.

```sql
CREATE VIEW dbo.BV_ClienteActual AS
WITH Versiones AS (
    SELECT h.ClienteID,
           s.ClienteNombre,
           s.FechaCarga,
           ROW_NUMBER() OVER (
               PARTITION BY h.ClienteID
               ORDER BY s.FechaCarga DESC
           ) AS rn
    FROM dbo.Hub_Cliente AS h
    JOIN dbo.Sat_Cliente AS s
      ON s.HubClienteKey = h.HubClienteKey
)
SELECT ClienteID, ClienteNombre, FechaCarga
FROM Versiones
WHERE rn = 1;
GO

SELECT * FROM dbo.BV_ClienteActual ORDER BY ClienteID;
```

**Comprueba:** C01 aparece como `Ana G. García`. Los datos antiguos siguen disponibles en `Sat_Cliente`.

![bv](images/bv.png)

## PASO 8. Data Mart: una vista sencilla para analizar ventas

Creamos una vista de consumo que une Link, Satellites y la regla de cliente vigente. En una plataforma más grande, esta capa podría materializarse como un esquema estrella con tablas de hechos y dimensiones.

```sql
CREATE VIEW dbo.Vista_Mart_Ventas AS
WITH ProductoActual AS (
    SELECT h.HubProductoKey,
           s.ProductoNombre,
           ROW_NUMBER() OVER (
               PARTITION BY h.HubProductoKey
               ORDER BY s.FechaCarga DESC
           ) AS rn
    FROM dbo.Hub_Producto AS h
    JOIN dbo.Sat_Producto AS s
      ON s.HubProductoKey = h.HubProductoKey
),
VentaActual AS (
    SELECT LinkVentaKey, FechaVenta, Cantidad,
           ROW_NUMBER() OVER (
               PARTITION BY LinkVentaKey
               ORDER BY FechaCarga DESC
           ) AS rn
    FROM dbo.Sat_Venta
)
SELECT l.VentaID,
       v.FechaVenta,
       c.ClienteNombre,
       p.ProductoNombre,
       v.Cantidad
FROM dbo.Link_Venta AS l
JOIN dbo.Hub_Cliente AS hc
  ON hc.HubClienteKey = l.HubClienteKey
JOIN dbo.BV_ClienteActual AS c
  ON c.ClienteID = hc.ClienteID
JOIN ProductoActual AS p
  ON p.HubProductoKey = l.HubProductoKey AND p.rn = 1
JOIN VentaActual AS v
  ON v.LinkVentaKey = l.LinkVentaKey AND v.rn = 1;
GO

SELECT * FROM dbo.Vista_Mart_Ventas ORDER BY VentaID;
```
![vista](images/vistaanalisisdeventas.png)

Para responder a la pregunta **«¿cuántas unidades se han vendido por producto?»**, ejecuta:

```sql
SELECT ProductoNombre,
       SUM(Cantidad) AS UnidadesVendidas
FROM dbo.Vista_Mart_Ventas
GROUP BY ProductoNombre
ORDER BY UnidadesVendidas DESC;
```
![uxp](images/unidadesxproducto.png)

> Este Data Mart es una **vista de consumo simplificada**, no un esquema estrella completo. Permite comprender el recorrido hasta la capa analítica sin introducir todavía `FactVentas` y dimensiones dimensionales.
>

## 9. Comprobación final

Ejecuta este bloque para comprobar el número de registros:

```sql
SELECT 'Hub_Cliente' AS Tabla, COUNT(*) AS Filas FROM dbo.Hub_Cliente
UNION ALL SELECT 'Hub_Producto', COUNT(*) FROM dbo.Hub_Producto
UNION ALL SELECT 'Sat_Cliente', COUNT(*) FROM dbo.Sat_Cliente
UNION ALL SELECT 'Sat_Producto', COUNT(*) FROM dbo.Sat_Producto
UNION ALL SELECT 'Link_Venta', COUNT(*) FROM dbo.Link_Venta
UNION ALL SELECT 'Sat_Venta', COUNT(*) FROM dbo.Sat_Venta;
```
![comprobacionfinal](images/comprobacionfinal.png)

## 10. Responde a las siguientes preguntas

1. ¿Qué información almacena un **Hub** y qué información almacena un **Satellite**?

Hub: Almacena las claves de negocio únicas que identifican las entidades principales, como clientes, productos o pedidos. No almacena información descriptiva ni jerarquías.
Satellite: Almacena la información descriptiva y los cambios históricos de las entidades asociadas a un Hub o a un Link. Por ejemplo, el nombre, la dirección o el teléfono de un cliente.

2. ¿Por qué `Link_Venta` necesita referencias a los Hubs de cliente y producto?

Porque link sirve para relacionar las entidades por lo que necesita las refencias de las dos tablas que se quiere enlazar

3. ¿Qué ocurre con el valor antiguo del nombre de Ana después de insertar la nueva versión?

El cambio se mantiene en satellite, se guarda el mismo ClienteId pero cambia el nombre ya que Satellite sirve como histórico


4. ¿Por qué el Business Vault puede usar una vista sin copiar físicamente los datos?

Porque una vista permite aplicar reglas de negocio y consultar los datos del Raw Vault sin duplicarlos físicamente, ahorrando almacenamiento y evitando redundancias.


5. ¿Qué diferencia existe entre una vista de Data Mart y un Data Mart dimensional con tablas de hechos y dimensiones?

Una vista de Data Mart permite consultar datos mediante SQL sin duplicarlos físicamente, mientras que un Data Mart dimensional organiza la información en tablas de hechos (métricas) y dimensiones (información descriptiva) para facilitar el análisis.


6. ¿Por qué `FechaCarga` es importante para la trazabilidad?

FechaCarga es importante para la trazabilidad porque permite conocer cuándo se incorporó cada registro al sistema, facilitando el seguimiento de los cambios, las auditorías y la reconstrucción del histórico.

## **11. Ejercicio**

Añade una nueva venta en `Stage_Ventas` con `VentaID = 4`, cliente `C02`, producto `P01`, fecha `2026-10-03` y cantidad `5`. Diseña una **carga incremental** para insertar únicamente las claves, relaciones y versiones que aún no existen en el Raw Vault. No vuelvas a ejecutar directamente los `INSERT` iniciales porque pueden generar duplicados o errores de clave primaria.

## PASO 1. Insertar la nueva venta en Stage

```sql
INSERT INTO dbo.Stage_Ventas
    (VentaID, ClienteID, ClienteNombre, ProductoID,
     ProductoNombre, FechaVenta, Cantidad, FechaCarga, RecordSource)
VALUES
    (4, 'C02', 'Luis Pérez', 'P01',
     'Teclado', '2026-10-03', 5, '2026-10-14T09:00:00', 'TIENDA');

```sql

## PASO 2. Carga incremental de los Hubs

```sql
-- Hub Cliente
INSERT INTO dbo.Hub_Cliente
    (ClienteID, FechaCarga, RecordSource)
SELECT s.ClienteID, s.FechaCarga, s.RecordSource
FROM dbo.Stage_Ventas AS s
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Hub_Cliente AS h
    WHERE h.ClienteID = s.ClienteID
);

-- Hub Producto
INSERT INTO dbo.Hub_Producto
    (ProductoID, FechaCarga, RecordSource)
SELECT s.ProductoID, s.FechaCarga, s.RecordSource
FROM dbo.Stage_Ventas AS s
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Hub_Producto AS h
    WHERE h.ProductoID = s.ProductoID
);
```
![ejer2](images/ejerp2.png)
Resultado: No se inserta ningún Hub nuevo, porque C02 y P01 ya existen.

## Paso 3. Carga incremental de los Satellites descriptivos

Comprobamos si ya existe una versión con los mismos atributos. Así evitamos crear una versión nueva únicamente porque haya cambiado FechaCarga.

```sql
-- Satellite Cliente
INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT h.HubClienteKey, s.FechaCarga,
       s.ClienteNombre, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Cliente AS h
    ON h.ClienteID = s.ClienteID
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Sat_Cliente AS sc
    WHERE sc.HubClienteKey = h.HubClienteKey
      AND sc.ClienteNombre = s.ClienteNombre
);

-- Satellite Producto
INSERT INTO dbo.Sat_Producto
    (HubProductoKey, FechaCarga, ProductoNombre, RecordSource)
SELECT h.HubProductoKey, s.FechaCarga,
       s.ProductoNombre, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Producto AS h
    ON h.ProductoID = s.ProductoID
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Sat_Producto AS sp
    WHERE sp.HubProductoKey = h.HubProductoKey
      AND sp.ProductoNombre = s.ProductoNombre
);
```
![ejer3](images/ejerp3.png)

## Paso 4. Carga incremental del Link
Aquí sí existe una nueva venta, con VentaID = 4.

```sql 
INSERT INTO dbo.Link_Venta
    (VentaID, HubClienteKey, HubProductoKey, FechaCarga, RecordSource)
SELECT
    s.VentaID,
    c.HubClienteKey,
    p.HubProductoKey,
    s.FechaCarga,
    s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Cliente AS c
    ON c.ClienteID = s.ClienteID
JOIN dbo.Hub_Producto AS p
    ON p.ProductoID = s.ProductoID
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Link_Venta AS l
    WHERE l.VentaID = s.VentaID
);

```
![ejer4](images/ejerp4.png)

## Paso 5. Carga incremental del Satellite de ventas

```sql
INSERT INTO dbo.Sat_Venta
    (LinkVentaKey, FechaCarga, FechaVenta, Cantidad, RecordSource)
SELECT
    l.LinkVentaKey,
    s.FechaCarga,
    s.FechaVenta,
    s.Cantidad,
    s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Link_Venta AS l
    ON l.VentaID = s.VentaID
WHERE s.VentaID = 4
AND NOT EXISTS (
    SELECT 1
    FROM dbo.Sat_Venta AS sv
    WHERE sv.LinkVentaKey = l.LinkVentaKey
      AND sv.FechaCarga = s.FechaCarga
);

```
Aquí insertamos la versión de la venta con fecha 2026-10-03 y cantidad 5. La comprobación respeta la clave primaria compuesta de tu Satellite.

![ejer5](images/ejerp5.png)

## Paso 6. Comprobar los resultados
```sql
SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
SELECT * FROM dbo.Link_Venta;
SELECT * FROM dbo.Sat_Venta;

```
![ejerp6](images/ejerp6.png)