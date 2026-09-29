## PRÁCTICA 7

### Paso 1. Crear la base de datos con nivel de compatibilidad 170

USE master;
GO

IF DB_ID(N'SonoraDB') IS NOT NULL
BEGIN
    ALTER DATABASE SonoraDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE SonoraDB;
END;
GO

CREATE DATABASE SonoraDB;
GO

ALTER DATABASE SonoraDB SET COMPATIBILITY_LEVEL = 170;
GO

SELECT name, compatibility_level
FROM sys.databases
WHERE name = N'SonoraDB';
GO

### Paso 3. Crear las tablas con sus claves primarias y foráneas

```sql
USE SonoraDB;
GO

CREATE TABLE dbo.generos (
    genero_id        int           NOT NULL,
    nombre           nvarchar(50)  NOT NULL,
    genero_padre_id  int           NULL,
    CONSTRAINT PK_generos PRIMARY KEY (genero_id),
    CONSTRAINT FK_generos_genero_padre FOREIGN KEY (genero_padre_id)
        REFERENCES dbo.generos (genero_id)
);

CREATE TABLE dbo.artistas (
    artista_id  int            NOT NULL,
    nombre      nvarchar(100)  NOT NULL,
    pais        char(2)        NOT NULL,
    genero_id   int            NOT NULL,
    CONSTRAINT PK_artistas PRIMARY KEY (artista_id),
    CONSTRAINT FK_artistas_generos FOREIGN KEY (genero_id)
        REFERENCES dbo.generos (genero_id)
);

CREATE TABLE dbo.canciones (
    cancion_id         int            NOT NULL,
    titulo             nvarchar(150)  NOT NULL,
    artista_id         int            NOT NULL,
    genero_id          int            NOT NULL,
    duracion_seg       int            NOT NULL,
    fecha_lanzamiento  date           NOT NULL,
    CONSTRAINT PK_canciones PRIMARY KEY (cancion_id),
    CONSTRAINT FK_canciones_artistas FOREIGN KEY (artista_id)
        REFERENCES dbo.artistas (artista_id),
    CONSTRAINT FK_canciones_generos FOREIGN KEY (genero_id)
        REFERENCES dbo.generos (genero_id)
);

CREATE TABLE dbo.usuarios (
    usuario_id        int            NOT NULL,
    nombre_usuario    nvarchar(50)   NOT NULL,
    email             nvarchar(150)  NOT NULL,
    pais              char(2)        NOT NULL,
    plan_suscripcion  nvarchar(20)   NOT NULL,
    fecha_alta        date           NOT NULL,
    CONSTRAINT PK_usuarios PRIMARY KEY (usuario_id)
);

CREATE TABLE dbo.reproducciones (
    reproduccion_id      int           NOT NULL,
    usuario_id           int           NOT NULL,
    cancion_id           int           NULL,
    fecha_hora           datetime2(0)  NOT NULL,
    segundos_escuchados  int           NOT NULL,
    dispositivo          nvarchar(20)  NOT NULL,
    tipo_contenido       nvarchar(10)  NOT NULL,
    CONSTRAINT PK_reproducciones PRIMARY KEY (reproduccion_id),
    CONSTRAINT FK_reproducciones_usuarios FOREIGN KEY (usuario_id)
        REFERENCES dbo.usuarios (usuario_id),
    CONSTRAINT FK_reproducciones_canciones FOREIGN KEY (cancion_id)
        REFERENCES dbo.canciones (cancion_id),
    CONSTRAINT CK_reproducciones_tipo_contenido
        CHECK (tipo_contenido IN (N'Canción', N'Anuncio'))
);

CREATE TABLE dbo.empleados (
    empleado_id  int            NOT NULL,
    nombre       nvarchar(100)  NOT NULL,
    puesto       nvarchar(50)   NOT NULL,
    jefe_id      int            NULL,
    CONSTRAINT PK_empleados PRIMARY KEY (empleado_id),
    CONSTRAINT FK_empleados_jefe FOREIGN KEY (jefe_id)
        REFERENCES dbo.empleados (empleado_id)
);

-- Tablas de staging: sin claves ni restricciones
CREATE TABLE dbo.stg_reproducciones (
    reproduccion_id      int,
    usuario_id           int,
    cancion_id           int,
    fecha_hora           datetime2(0),
    segundos_escuchados  int,
    dispositivo          nvarchar(20),
    tipo_contenido       nvarchar(10)
);

CREATE TABLE dbo.stg_usuarios (
    usuario_id        int,
    nombre_usuario    nvarchar(50),
    email             nvarchar(150),
    pais              char(2),
    plan_suscripcion  nvarchar(20),
    fecha_alta        date
);
GO

```
### Paso 4. Cargar los datos

```

INSERT INTO dbo.generos (genero_id, nombre, genero_padre_id) VALUES
(1, N'Música', NULL),
(2, N'Pop', 1), (3, N'Urbano', 1), (4, N'Rock', 1), (5, N'Electrónica', 1),
(6, N'Reguetón', 3), (7, N'Trap', 3), (8, N'Hip Hop', 3),
(9, N'Indie', 4), (10, N'Metal', 4),
(11, N'House', 5), (12, N'Techno', 5),
(13, N'Dembow', 6);

INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id) VALUES
(1, N'Luna Roja', 'ES', 2),
(2, N'MC Brisa', 'PR', 6),
(3, N'Kaiser Beats', 'DE', 12),
(4, N'Los Voltios', 'AR', 9),
(5, N'Nébula', 'MX', 7),
(6, N'Hierro Fundido', 'ES', 10),
(7, N'DJ Coral', 'CO', 11),
(8, N'Verso Libre', 'ES', 8),
(9, N'Sara Cometa', 'ES', 2);

INSERT INTO dbo.canciones (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento) VALUES
(101, N'Verano en Bucle',   1, 2,  185, '2026-06-12'),
(102, N'Neón',              1, 2,  201, '2025-11-03'),
(103, N'Perreo Lunar',      2, 6,  176, '2026-07-01'),
(104, N'Calle 23',          2, 6,  190, '2026-03-15'),
(105, N'Fábrica 4AM',       3, 12, 412, '2025-09-20'),
(106, N'Corriente Alterna', 4, 9,  234, '2026-02-10'),
(107, N'Cables Sueltos',    4, 9,  198, '2024-05-08'),
(108, N'Humo Violeta',      5, 7,  167, '2026-08-22'),
(109, N'Diamantes Rotos',   5, 7,  182, '2026-04-30'),
(110, N'Forja',             6, 10, 305, '2023-10-31'),
(111, N'Marea Alta',        7, 11, 356, '2026-05-19'),
(112, N'Rimas de Barrio',   8, 8,  214, '2025-12-01'),
(113, N'Galaxia Dembow',    2, 13, 158, '2026-09-04'),
(114, N'Sin Cobertura',     5, 7,  175, '2026-09-18'),
(115, N'Latido',            7, 11, 330, '2025-07-07');

INSERT INTO dbo.usuarios (usuario_id, nombre_usuario, email, pais, plan_suscripcion, fecha_alta) VALUES
(1, N'alexbeats',  N'alex.beats@mail.com',  'ES', N'Premium',  '2025-01-10'),
(2, N'marta_rock', N'marta.rock@mail.com',  'ES', N'Free',     '2025-06-02'),
(3, N'juanpi',     N'juanpi@mail.com',      'MX', N'Premium',  '2024-11-20'),
(4, N'sofi.trap',  N'sofi.trap@mail.com',   'AR', N'Familiar', '2026-02-14'),
(5, N'dani_dj',    N'dani.dj@mail.com',     'CO', N'Free',     '2026-08-30'),
(6, N'lucia.m',    N'lucia.m@mail.com',     'ES', N'Premium',  '2026-09-01'),
(7, N'nachox',     N'nachox@mail.com',      'MX', N'Free',     '2025-03-18'),
(8, N'vale_indie', N'vale.indie@mail.com',  'AR', N'Premium',  '2026-05-05');

INSERT INTO dbo.reproducciones (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(1,  1, 103,  '2026-09-14 08:15', 176, N'Móvil',      N'Canción'),
(2,  1, 108,  '2026-09-14 08:18', 167, N'Móvil',      N'Canción'),
(3,  1, 103,  '2026-09-14 09:55', 176, N'Web',        N'Canción'),
(4,  2, 106,  '2026-09-14 10:02', 234, N'Web',        N'Canción'),
(5,  2, NULL, '2026-09-14 10:06', 30,  N'Web',        N'Anuncio'),
(6,  2, 110,  '2026-09-14 10:07', 120, N'Web',        N'Canción'),
(7,  3, 105,  '2026-09-14 23:10', 412, N'Escritorio', N'Canción'),
(8,  3, 111,  '2026-09-15 00:05', 356, N'Escritorio', N'Canción'),
(9,  4, 108,  '2026-09-15 17:30', 167, N'Móvil',      N'Canción'),
(10, 4, 109,  '2026-09-15 17:33', 20,  N'Móvil',      N'Canción'),
(11, 4, 103,  '2026-09-15 17:35', 176, N'Móvil',      N'Canción'),
(12, 5, NULL, '2026-09-15 21:00', 30,  N'Móvil',      N'Anuncio'),
(13, 5, 111,  '2026-09-15 21:01', 356, N'Móvil',      N'Canción'),
(14, 1, 101,  '2026-09-16 07:50', 185, N'Móvil',      N'Canción'),
(15, 6, 101,  '2026-09-16 12:00', 185, N'Smart TV',   N'Canción'),
(16, 6, 102,  '2026-09-16 12:04', 201, N'Smart TV',   N'Canción'),
(17, 6, 101,  '2026-09-16 12:08', 15,  N'Smart TV',   N'Canción'),
(18, 7, 112,  '2026-09-16 16:20', 214, N'Móvil',      N'Canción'),
(19, 7, NULL, '2026-09-16 16:24', 30,  N'Móvil',      N'Anuncio'),
(20, 7, 104,  '2026-09-16 16:25', 190, N'Móvil',      N'Canción'),
(21, 3, 106,  '2026-09-17 09:10', 234, N'Web',        N'Canción'),
(22, 3, 107,  '2026-09-17 09:14', 198, N'Web',        N'Canción'),
(23, 2, 107,  '2026-09-17 18:45', 198, N'Móvil',      N'Canción'),
(24, 4, 113,  '2026-09-18 20:00', 158, N'Móvil',      N'Canción'),
(25, 4, 103,  '2026-09-18 20:03', 176, N'Móvil',      N'Canción'),
(26, 1, 113,  '2026-09-18 22:30', 158, N'Móvil',      N'Canción'),
(27, 5, 105,  '2026-09-19 02:15', 200, N'Móvil',      N'Canción'),
(28, 6, 109,  '2026-09-19 11:00', 182, N'Smart TV',   N'Canción'),
(29, 7, 103,  '2026-09-19 13:40', 176, N'Móvil',      N'Canción'),
(30, 1, 103,  '2026-09-20 09:05', 176, N'Móvil',      N'Canción'),
(31, 3, 112,  '2026-09-20 10:30', 214, N'Escritorio', N'Canción'),
(32, 2, NULL, '2026-09-20 18:00', 30,  N'Web',        N'Anuncio'),
(33, 2, 106,  '2026-09-20 18:01', 234, N'Web',        N'Canción');

-- Lote con las reproducciones del 21/09, recibido esa noche: las filas 32 y 33 llegan repetidas (ya estaban cargadas)
INSERT INTO dbo.stg_reproducciones (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(32, 2, NULL, '2026-09-20 18:00', 30,  N'Web',        N'Anuncio'),
(33, 2, 106,  '2026-09-20 18:01', 234, N'Web',        N'Canción'),
(34, 6, 113,  '2026-09-21 08:00', 158, N'Smart TV',   N'Canción'),
(35, 4, 114,  '2026-09-21 18:30', 22,  N'Móvil',      N'Canción'),
(36, 3, 110,  '2026-09-21 21:00', 305, N'Escritorio', N'Canción'),
(37, 5, NULL, '2026-09-21 22:00', 30,  N'Móvil',      N'Anuncio'),
(38, 5, 104,  '2026-09-21 22:01', 190, N'Móvil',      N'Canción');

-- Lote de altas: los usuarios 6 y 8 ya existen
INSERT INTO dbo.stg_usuarios (usuario_id, nombre_usuario, email, pais, plan_suscripcion, fecha_alta) VALUES
(6,  N'lucia.m',      N'lucia.m@mail.com',      'ES', N'Premium', '2026-09-01'),
(8,  N'vale_indie',   N'vale.indie@mail.com',   'AR', N'Premium', '2026-05-05'),
(9,  N'pau.synth',    N'pau.synth@mail.com',    'ES', N'Free',    '2026-09-21'),
(10, N'kiara_perreo', N'kiara.perreo@mail.com', 'PR', N'Premium', '2026-09-21');

INSERT INTO dbo.empleados (empleado_id, nombre, puesto, jefe_id) VALUES
(1,  N'Irene Salas',   N'CEO',               NULL),
(2,  N'Tomás Vidal',   N'CTO',               1),
(3,  N'Nuria Campos',  N'CMO',               1),
(4,  N'Raúl Benet',    N'Head of Data',      2),
(5,  N'Elena Ruiz',    N'Data Engineer',     4),
(6,  N'Pablo Ortega',  N'Data Engineer',     4),
(7,  N'Carmen Lozano', N'Data Analyst',      4),
(8,  N'Hugo Marín',    N'Backend Lead',      2),
(9,  N'Laura Gil',     N'Marketing Manager', 3),
(10, N'Andrés Pozo',   N'Community Manager', 9);
GO

```

## EJERCICIO 1
```
SELECT @@VERSION AS version_completa,
       SERVERPROPERTY('ProductMajorVersion') AS version_principal;
```

## EJERCICIO 2
```
SELECT name AS nombre_tabla
FROM sys.tables
ORDER BY name ASC;

```

## EJERCICIO 3

```
SELECT COLUMN_NAME,DATA_TYPE,CHARACTER_MAXIMUM_LENGTH,IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS where TABLE_NAME=N'reproducciones'

```

## EJERCICIO 4
```
SELECT nombre_usuario,plan_suscripcion,fecha_alta 
from usuarios 
where pais='ES'
ORDER BY fecha_alta ASC
```

## EJERCICIO 5

```
SELECT titulo,duracion_seg,fecha_lanzamiento 
FROM canciones where duracion_seg BETWEEN 170 AND 200 
AND fecha_lanzamiento BETWEEN '2026-01-01' AND '2026-12-31'
ORDER BY fecha_lanzamiento

```

## EJERCICIO 6
```
SELECT nombre_usuario FROM usuarios
where nombre_usuario like '%[_]%'
ORDER BY nombre_usuario ASC

```

Devuelve los 8 usuarios porque, dentro de LIKE, el guion bajo _ es un comodín que representa cualquier carácter individual. Por tanto, '%_%' encuentra cualquier nombre que tenga al menos un carácter, aunque no contenga un guion bajo literal.

## EJERCICIO 7
```
SELECT DISTINCT (dispositivo)
FROM reproducciones
ORDER BY dispositivo ASC

```
## EJERCICIO 8
```
SELECT reproduccion_id,usuario_id,fecha_hora
FROM reproducciones
WHERE cancion_id IS NULL
ORDER BY reproduccion_id;
```

## EJERCICIO 9
```
SELECT TOP (2) WITH TIES reproduccion_id,usuario_id,cancion_id,segundos_escuchados 
FROM reproducciones 
ORDER BY segundos_escuchados DESC	
```

## EJERCICIO 10

```
SELECT titulo
FROM dbo.canciones
ORDER BY titulo
OFFSET 5 ROWS
FETCH NEXT 5 ROWS ONLY;
```

## EJERCICIO 11

´´´
SELECT
    titulo,
    duracion_seg,
    CASE
        WHEN duracion_seg < 180 THEN 'Corta'
        WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media'
        ELSE 'Larga'
    END AS categoria
FROM canciones
WHERE artista_id = 5
ORDER BY titulo;

´´´

## EJERCICIO 12

´´´
SELECT nombre,LEN(nombre) as longitud,CONCAT(nombre ,'(',pais,')' ) AS etiqueta
from artistas
´´´

´´´
SELECT nombre,
    nombre || ' (' || UPPER(pais) || ')' AS etiqueta,
    LEN(nombre) AS longitud
FROM artistas
ORDER BY nombre;
´´´

## EJERCICIO 13

´´´
SELECT nombre_usuario,fecha_alta, DATEDIFF(DAY,fecha_alta,'20260924') AS dias_antiguedad 
FROM dbo.usuarios
ORDER BY fecha_alta ASC	
´´´

## EJERCICIO 14
´´´
SELECT
    CAST(fecha_hora AS date) AS fecha,
    CAST(fecha_hora AS time(0)) AS hora,
    segundos_escuchados
FROM dbo.reproducciones
WHERE usuario_id = 3
ORDER BY fecha_hora;
´´´

## EJERCICIO 15
´´´
SELECT 
	COUNT(cancion_id) AS num_canciones,
	MIN(duracion_seg) AS duracion_min,
	MAX(duracion_seg) AS duracion_max,
	AVG(duracion_seg) AS media_entera,
	AVG(CAST(duracion_seg AS DECIMAL(10,2))) AS media_decimal

FROM dbo.canciones

´´´

## EJERCICIO 16

´´´
SELECT 
	COUNT(*) AS total_filas,
	COUNT(cancion_id) AS con_cancion,
	COUNT(DISTINCT cancion_id) AS canciones_distintas,
	COUNT(DISTINCT usuario_id) AS usuarios_distintos

FROM reproducciones

´´´

La explicación de porque total_filas y con_cancion es distinto es porque el primero coge todos los datos, incluso los nulos, en cambio, con_cancion el count no acepta nulos

## EJERCICIO 17
```
SELECT 
	dispositivo,
	COUNT(reproduccion_id) AS reproducciones,
	SUM(segundos_escuchados) AS segundos,
	CAST(SUM(segundos_escuchados)/ 60.0 AS DECIMAL(10,1)) AS minutos
	FROM reproducciones
	GROUP BY dispositivo
	ORDER BY reproducciones DESC;
```

## EJERCICIO 18

´´´
SELECT
   
    CASE
        WHEN duracion_seg < 180 THEN 'Corta'
        WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media'
        ELSE 'Larga'
    END AS categoria,
    COUNT(cancion_id) AS num_canciones,
    AVG(duracion_seg) AS duracion_media
    
FROM canciones

GROUP BY 
CASE
        WHEN duracion_seg < 180 THEN 'Corta'
        WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media'
        ELSE 'Larga'
        END
ORDER BY num_canciones DESC,categoria ASC;
´´´

## EJERCICIO 19

´´´
SELECT
    u.nombre_usuario,
    COUNT(*) AS numero_reproducciones,
    SUM(r.segundos_escuchados) AS total_segundos
FROM dbo.usuarios AS u
INNER JOIN dbo.reproducciones AS r
    ON u.usuario_id = r.usuario_id
WHERE r.tipo_contenido = 'Canción'
GROUP BY u.usuario_id, u.nombre_usuario
HAVING COUNT(*) > 3
   AND SUM(r.segundos_escuchados) > 800
ORDER BY total_segundos DESC;
´´´

## EJERCICIO 20
```
SELECT u.plan_suscripcion, r.tipo_contenido,COUNT(r.reproduccion_id) as totsl_reproducciones

FROM dbo.reproducciones as r

INNER JOIN dbo.usuarios as u
ON u.usuario_id=r.usuario_id
GROUP BY r.tipo_contenido,u.plan_suscripcion

```
