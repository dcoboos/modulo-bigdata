--Crear la base de datos

CREATE DATABASE KimballTienda;
GO

USE KimballTienda;
GO
-- Crear Stage_Ventas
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

-- Dimension Producto
CREATE TABLE DimProducto (
    ProductoKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductoID INT,
    Producto NVARCHAR(50)
);

INSERT INTO DimProducto (ProductoID, Producto)
SELECT DISTINCT ProductoID, Producto
FROM Stage_Ventas;

SELECT * FROM DimProducto;

-- DimFecha

CREATE TABLE DimFecha (
    FechaKey DATE PRIMARY KEY
);

INSERT INTO DimFecha (FechaKey)
SELECT DISTINCT Fecha
FROM Stage_Ventas;

SELECT * FROM DimFecha;

-- Tabla de hechos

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

-- Ejecutar el ETL: Stage → Data Mart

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
    
-- Consultar nuestro Data Mart
SELECT
    p.Producto,
    SUM(f.Cantidad) AS UnidadesVendidas,
    SUM(f.Importe) AS TotalVentas
FROM FactVentas AS f
INNER JOIN DimProducto AS p
    ON f.ProductoKey = p.ProductoKey
GROUP BY p.Producto
ORDER BY TotalVentas DESC;