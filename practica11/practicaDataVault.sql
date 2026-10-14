
-- CREACIÓN BBDD
USE master;
GO

IF DB_ID(N'PracticaDataVault') IS NULL
    CREATE DATABASE PracticaDataVault;
GO

USE PracticaDataVault;
GO
-- CREACIÓN E INSERCIÓN DE DATOS DE Stage_Ventas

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

--Creación tablas Hubs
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

-- Insertamos una fila por clave de negocio. `ROW_NUMBER()` selecciona un registro estable por clave si aparece varias veces en Stage.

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

-- Raw Vault: crear los Satellites descriptivos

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

-- Cargamos las descripciones sin duplicar las observaciones repetidas de Stage:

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

-- Crear el Link y el Satellite de ventas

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

-- Simular un cambio y conservar el histórico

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
GO
-- Business Vault: obtener el nombre vigente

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

GO
--Data Mart: una vista sencilla para analizar ventas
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

--¿cuántas unidades se han vendido por producto?

SELECT ProductoNombre,
       SUM(Cantidad) AS UnidadesVendidas
FROM dbo.Vista_Mart_Ventas
GROUP BY ProductoNombre
ORDER BY UnidadesVendidas DESC;

-- Comprobación final

SELECT 'Hub_Cliente' AS Tabla, COUNT(*) AS Filas FROM dbo.Hub_Cliente
UNION ALL SELECT 'Hub_Producto', COUNT(*) FROM dbo.Hub_Producto
UNION ALL SELECT 'Sat_Cliente', COUNT(*) FROM dbo.Sat_Cliente
UNION ALL SELECT 'Sat_Producto', COUNT(*) FROM dbo.Sat_Producto
UNION ALL SELECT 'Link_Venta', COUNT(*) FROM dbo.Link_Venta
UNION ALL SELECT 'Sat_Venta', COUNT(*) FROM dbo.Sat_Venta;


-- EJERCICIO 

--Insertar la nueva venta en Stage

INSERT INTO dbo.Stage_Ventas
    (VentaID, ClienteID, ClienteNombre, ProductoID,
     ProductoNombre, FechaVenta, Cantidad, FechaCarga, RecordSource)
VALUES
    (4, 'C02', 'Luis Pérez', 'P01',
     'Teclado', '2026-10-03', 5, '2026-10-14T09:00:00', 'TIENDA');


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

-- -- Satellite Cliente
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

-- Carga incremental del Link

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

-- Carga incremental del Satellite de ventas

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

--Comprobar los resultados

SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
SELECT * FROM dbo.Link_Venta;
SELECT * FROM dbo.Sat_Venta;
