-- Ejecutar como administrador Entra, tras autorizar el permiso.
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'adf-practica1-dc231126')
    CREATE USER [adf-practica1-dc231126] FROM EXTERNAL PROVIDER;
GRANT SELECT ON OBJECT::etl.vw_ventas_extraccion TO [adf-practica1-dc231126];
SELECT name, type_desc FROM sys.database_principals WHERE name = N'adf-practica1-dc231126';
