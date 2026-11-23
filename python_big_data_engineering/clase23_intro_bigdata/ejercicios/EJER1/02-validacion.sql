SELECT N'Clientes' AS Entidad, COUNT(*) AS Registros FROM dbo.Clientes
UNION ALL SELECT N'Productos', COUNT(*) FROM dbo.Productos
UNION ALL SELECT N'Tiendas', COUNT(*) FROM dbo.Tiendas
UNION ALL SELECT N'Ventas', COUNT(*) FROM dbo.Ventas
UNION ALL SELECT N'Vista extraccion', COUNT(*) FROM etl.vw_ventas_extraccion;
