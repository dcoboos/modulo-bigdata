
## PRACTICA 10

## EJERCICIOS CTAS

## EJERCICIO 2 

```
DROP TABLE IF EXISTS dbo.usuarios_latam

SELECT u.usuario_id,u.nombre_usuario,pais,plan_suscripcion
INTO dbo.usuarios_latam
FROM dbo.usuarios as u
where pais IN('MX','AR','CO','PR')


select * from dbo.usuarios_latam
ORDER BY pais,nombre_usuario
```

## EJERCICIO 3

```
DROP TABLE IF EXISTS dbo.anuncios_emitidos

SELECT reproduccion_id,usuario_id,fecha_hora,dispositivo
INTO dbo.anuncios_emitidos
FROM dbo.reproducciones as r
WHERE tipo_contenido='Anuncio'

SELECT * FROM dbo.anuncios_emitidos
ORDER BY reproduccion_id,usuario_id
```

## EJERCICIO 4

```
SELECT u.pais as pais_usuario, a.pais as pais_artista, COUNT(*) as total
INTO dbo.cruce_paises
FROM dbo.reproducciones AS r
JOIN dbo.usuarios  AS u ON u.usuario_id = r.usuario_id
JOIN dbo.canciones AS c ON c.cancion_id = r.cancion_id
JOIN dbo.artistas  AS a ON a.artista_id = c.artista_id
WHERE r.tipo_contenido = N'Canción'
  AND r.segundos_escuchados >= 30
GROUP BY u.pais, a.pais;


SELECT TOP (5)
    pais_usuario,
    pais_artista,
    total
FROM dbo.cruce_paises
ORDER BY
    total DESC,
    pais_usuario ASC,
    pais_artista ASC;
```

## EJERCICIO 6

```
DROP TABLE IF EXISTS dbo.canciones_ficha

SELECT c.cancion_id,c.titulo,
CAST(ROUND(duracion_seg/60.0,1) AS DECIMAL(4,1)) AS duracion_min,
CAST(CASE
WHEN duracion_seg>300 THEN 'LARGA'
WHEN duracion_seg>=180 and duracion_seg<=299 THEN 'MEDIA'
ELSE 'CORTA'
END

AS VARCHAR(10)) as categoria 

INTO dbo.canciones_ficha
FROM dbo.canciones as c

SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH,NUMERIC_PRECISION
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = N'dbo'
  AND TABLE_NAME = N'canciones_ficha'


SELECT categoria,COUNT(*) as canciones

FROM canciones_ficha
GROUP BY categoria
```

## EJERCICIO 7

```
DROP TABLE IF EXISTS dbo.seguimiento_lanzamientos

SELECT 
c.cancion_id,c.titulo,c.fecha_lanzamiento,
CAST('Sin Revisar' as varchar(30)) as estado,
CAST(NULL as nvarchar(100)) as revisado_por,
CAST(null AS DATE) AS fecha_revision

INTO dbo.seguimiento_lanzamientos
FROM dbo.canciones as c
WHERE fecha_lanzamiento>'2026-08-01'

UPDATE dbo.seguimiento_lanzamientos
SET fecha_revision='2026-09-23',
revisado_por='Carmen Lozano',
estado='Revisado:apta para portada'
where titulo='Galaxia Dembow'

SELECT * FROM dbo.seguimiento_lanzamientos
```

## EJERCICIO 8

```
DROP TABLE IF EXISTS dbo.catalago_completo


SELECT 
    c.cancion_id,c.titulo,
    a.nombre as artista,a.pais as pais_artista,
    g.nombre as subgenero,gp.nombre as genero_padre
INTO dbo.catalago_completo

FROM canciones as c
INNER JOIN dbo.artistas as a
ON a.artista_id=c.artista_id
INNER JOIN dbo.generos as g
ON g.genero_id=a.genero_id
INNER JOIN dbo.generos as gp
ON gp.genero_id=g.genero_padre_id

SELECT 
    genero_padre,
    COUNT(*) as canciones

    FROM catalago_completo
    GROUP BY genero_padre
    ORDER BY canciones DESC,genero_padre DESC



SELECT * FROM generos
```

## EJERCICIO 9

```
DROP TABLE IF EXISTS dbo.actividad_usuarios

SELECT
    u.usuario_id,
    u.nombre_usuario,
    u.plan_suscripcion,
    COUNT(
        CASE
            WHEN r.tipo_contenido = 'Canción'
             AND r.segundos_escuchados >= 30
            THEN 1
        END
    ) AS validas,
    COUNT(
        CASE
            WHEN r.tipo_contenido = 'Canción'
             AND r.segundos_escuchados < 30
            THEN 1
        END
    ) AS saltos,
    COUNT(
        CASE
            WHEN r.tipo_contenido = 'Anuncio'
            THEN 1
        END
    ) AS anuncios
INTO dbo.actividad_usuarios
FROM dbo.usuarios AS u
LEFT JOIN dbo.reproducciones AS r
    ON r.usuario_id = u.usuario_id
GROUP BY
    u.usuario_id,
    u.nombre_usuario,
    u.plan_suscripcion;



SELECT * FROM actividad_usuarios
```

## EJERCICIO 10

**Apartado A**
```
DROP TABLE IF EXISTS dbo.organigrama_plano;

WITH organigrama
AS(
SELECT 
    empleado_id,nombre,puesto, 0 as nivel,
     CAST(nombre as varchar(50)) as ruta
    
FROM dbo.empleados
where jefe_id is null
UNION ALL

SELECT 
    e.empleado_id,e.nombre,e.puesto,o.nivel+1, CAST(o.nombre+' -> '+e.nombre as varchar(50)) as ruta
FROM dbo.empleados as e
INNER JOIN organigrama as o
ON o.empleado_id=e.jefe_id



)

SELECT
    empleado_id,
    nombre,
    puesto,
    nivel,
    ruta

INTO dbo.organigrama_plano
FROM organigrama
ORDER BY nivel, nombre;


SELECT
nivel,
COUNT(*) as empleados
FROM organigrama_plano
GROUP BY nivel
ORDER BY empleados 
```
**Apartado B**

```
SELECT
    nombre,
    puesto,
    nivel
FROM dbo.organigrama_plano
WHERE ruta LIKE '%Raúl Benet%'
ORDER BY nivel, nombre;
```

## EJERCICIO 11

```
DROP TABLE IF EXISTS dbo.personas_por_pais
SELECT 
u.nombre_usuario,u.pais,
	CAST((CASE 
	WHEN u.usuario_id is not null THEN 'Usuario'
	ELSE null 
	END) AS varchar(10))as usuarios
INTO dbo.personas_por_pais
FROM usuarios as u

UNION ALL
SELECT a.nombre,pais,
CAST((CASE 
	WHEN a.artista_id is not null THEN 'Artista'
	ELSE null
	END)AS varchar(10)) as artistas


FROM dbo.artistas as a

	SELECT pais,
	   SUM(CASE WHEN usuarios = 'Usuario' THEN 1 ELSE 0 END) AS usuarios,
	   SUM(CASE WHEN usuarios = 'Artista' THEN 1 ELSE 0 END) AS artistas
	FROM personas_por_pais
	GROUP BY pais
	ORDER BY usuarios DESC, pais ASC;
```

## EJERCICIO 12

```
DROP TABLE IF EXISTS dbo.foto_usuarios_plan

SELECT 
u.plan_suscripcion,COUNT(*) AS usuarios
INTO dbo.foto_usuarios_plan

FROM usuarios as u

GROUP BY u.plan_suscripcion
ORDER BY usuarios DESC


BEGIN TRAN

UPDATE usuarios
SET plan_suscripcion='Premium'
where nombre_usuario='nachox'

DROP TABLE IF EXISTS dbo.foto_usuarios_plan;

SELECT
    plan_suscripcion,
    COUNT(*) AS usuarios
INTO dbo.foto_usuarios_plan
FROM dbo.usuarios
GROUP BY plan_suscripcion;

SELECT *
FROM dbo.foto_usuarios_plan
ORDER BY usuarios DESC;

SELECT plan_suscripcion,
    COUNT(*) AS usuarios FROM usuarios
    GROUP BY plan_suscripcion;


BEGIN TRANSACTION
UPDATE dbo.usuarios
SET plan_suscripcion = 'Premium'
WHERE nombre_usuario = 'nachox';;


ROLLBACK
```



## TEMP TABLES

## EJERCICIO 1
```sql
DROP TABLE IF EXISTS #lanzamientos_2026;

SELECT
    c.cancion_id,
    c.titulo,
    a.nombre AS artista,
    c.fecha_lanzamiento
INTO #lanzamientos_2026
FROM dbo.canciones AS c
INNER JOIN dbo.artistas AS a
    ON a.artista_id = c.artista_id
WHERE c.fecha_lanzamiento >= '20260101'
  AND c.fecha_lanzamiento <  '20270101';

SELECT
    artista,
    COUNT(*) AS lanzamientos
FROM #lanzamientos_2026
GROUP BY artista
ORDER BY lanzamientos DESC, artista ASC;
```
![Ejer1](images/ejer1temptables.png)

## EJERCICIO 2

```sql
DROP TABLE IF EXISTS #usuarios_pago;

CREATE TABLE #usuarios_pago (
    usuario_id INT PRIMARY KEY,
    nombre_usuario NVARCHAR(100),
    pais NVARCHAR(2),
    plan_suscripcion NVARCHAR(50)
);

INSERT INTO #usuarios_pago (
    usuario_id,
    nombre_usuario,
    pais,
    plan_suscripcion
)
SELECT
    usuario_id,
    nombre_usuario,
    pais,
    plan_suscripcion
FROM dbo.usuarios
WHERE plan_suscripcion IN (N'Premium', N'Familiar');

SELECT
    pais,
    COUNT(*) AS usuarios_pago
FROM #usuarios_pago
GROUP BY pais
ORDER BY usuarios_pago DESC, pais ASC;
```
![ejer2](images/ejer2temptables.png)


## EJERCICIO 3

```sql
DROP TABLE IF EXISTS #largas;

SELECT
    cancion_id,
    titulo,
    duracion_seg
INTO #largas
FROM dbo.canciones
WHERE duracion_seg > 300;

SELECT COUNT(*) AS canciones_largas
FROM #largas;
```
![ejer4](images/ejer3temptables.png)

¿Falla la primera vez en una ventana nueva?
No, si la ventana nueva abre otra sesión, como ocurre normalmente en SSMS. La tabla #largas es temporal local y pertenece a la sesión que la creó; la nueva sesión puede crear su propia #largas sin conflicto.
## EJERCICIO 4

```sql
Primer lote: devuelve dos resultados:
a
2


b
2


Ambas tablas contienen las filas ES y MX.
Segundo lote: aparece el error «Debe declarar la variable de tabla '@paises'».
GO termina el lote anterior, por lo que @paises deja de estar disponible. Aunque #paises sigue existiendo, tampoco se devuelve c, porque el error de compilación impide ejecutar todo el segundo lote.
Tercer lote: devuelve:
e
2


La tabla temporal #paises sigue disponible porque los tres lotes utilizan la misma sesión.
La diferencia es:
Objeto	Alcance
#paises	Permanece entre lotes de la misma sesión.
@paises	Solo está disponible en el lote donde se declara.
```

## EJERCICIO 5

```sql
DROP TABLE IF EXISTS #validas;

SELECT
    reproduccion_id,
    usuario_id,
    cancion_id,
    segundos_escuchados,
    dispositivo
INTO #validas
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
  AND segundos_escuchados > 30;


  --A
  SELECT
    u.pais,
    COUNT(*) AS reproducciones,
    CAST(SUM(v.segundos_escuchados) / 60.0 AS decimal(10,1)) AS minutos
FROM #validas AS v
INNER JOIN dbo.usuarios AS u
    ON u.usuario_id = v.usuario_id
GROUP BY u.pais
ORDER BY reproducciones DESC, u.pais;

-- B

SELECT
    c.titulo
FROM dbo.canciones AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM #validas AS v
    WHERE v.cancion_id = c.cancion_id
)
ORDER BY c.titulo;

--C

SELECT
    u.nombre_usuario,
    u.plan_suscripcion
FROM dbo.usuarios AS u
WHERE NOT EXISTS (
    SELECT 1
    FROM #validas AS v
    WHERE v.usuario_id = u.usuario_id
)
ORDER BY u.nombre_usuario;
```
![ejer5](images/ejer5temptables.png)

## EJERCICIO 6

```sql
DECLARE @tarifas TABLE (
    plan_suscripcion NVARCHAR(50) PRIMARY KEY,
    euros_minuto DECIMAL(4,2) NOT NULL
);

INSERT INTO @tarifas (plan_suscripcion, euros_minuto)
VALUES
    (N'Premium',  0.08),
    (N'Familiar', 0.08),
    (N'Free',     0.02);

SELECT
    u.plan_suscripcion,
    CAST(
        SUM(v.segundos_escuchados) / 60.0
        AS DECIMAL(10,1)
    ) AS minutos,
    t.euros_minuto,
    CAST(
        SUM(v.segundos_escuchados) / 60.0 * t.euros_minuto
        AS DECIMAL(10,2)
    ) AS importe
FROM #validas_semana AS v
INNER JOIN dbo.usuarios AS u
    ON u.usuario_id = v.usuario_id
INNER JOIN @tarifas AS t
    ON t.plan_suscripcion = u.plan_suscripcion
GROUP BY
    u.plan_suscripcion,
    t.euros_minuto
ORDER BY importe DESC;

```
![ejer6](images/ejer6temptables.png)

## EJERCICIO 7

```sql
DROP TABLE IF EXISTS dbo.seguimiento_lanzamientos;

SELECT
    cancion_id,
    titulo,
    fecha_lanzamiento,
    CAST(N'Sin revisar' AS nvarchar(30)) AS estado,
    CAST(NULL AS nvarchar(100)) AS revisado_por,
    CAST(NULL AS date) AS fecha_revision
INTO dbo.seguimiento_lanzamientos
FROM dbo.canciones
WHERE fecha_lanzamiento >= '20260801';

UPDATE dbo.seguimiento_lanzamientos
SET
    estado = 'Revisado: apta para portada',
    revisado_por = 'Carmen Lozano',
    fecha_revision = '20260923'
WHERE titulo = 'Galaxia Dembow';

SELECT
    cancion_id,
    titulo,
    fecha_lanzamiento,
    estado,
    revisado_por,
    fecha_revision
FROM dbo.seguimiento_lanzamientos
ORDER BY fecha_lanzamiento;

```
![ejer7](images/ejer7temptables.png)

## EJERCICIO 8

```sql
DROP TABLE IF EXISTS dbo.catalogo_completo;

SELECT
    c.cancion_id,
    c.titulo,
    a.nombre AS artista,
    a.pais AS pais_artista,
    g.nombre AS genero,
    gp.nombre AS genero_padre
INTO dbo.catalogo_completo
FROM dbo.canciones AS c
INNER JOIN dbo.artistas AS a
    ON a.artista_id = c.artista_id
INNER JOIN dbo.generos AS g
    ON g.genero_id = c.genero_id
LEFT JOIN dbo.generos AS gp
    ON gp.genero_id = g.genero_padre_id;


    SELECT
    genero_padre,
    COUNT(*) AS canciones
FROM dbo.catalogo_completo
GROUP BY genero_padre
ORDER BY canciones DESC, genero_padre ASC;
```
![ejer8](images/ejer8temptables.png)

```sql
DROP TABLE IF EXISTS dbo.actividad_usuarios;

WITH recuentos AS (
    SELECT
        usuario_id,
        SUM(CASE
            WHEN tipo_contenido = N'Canción'
             AND segundos_escuchados > 30
            THEN 1 ELSE 0
        END) AS validas,
        SUM(CASE
            WHEN tipo_contenido = N'Canción'
             AND segundos_escuchados < 30
            THEN 1 ELSE 0
        END) AS saltos,
        SUM(CASE
            WHEN tipo_contenido = N'Anuncio'
            THEN 1 ELSE 0
        END) AS anuncios
    FROM dbo.reproducciones
    GROUP BY usuario_id
)
SELECT
    u.usuario_id,
    u.nombre_usuario,
    u.plan_suscripcion,
    COALESCE(r.validas, 0) AS validas,
    COALESCE(r.saltos, 0) AS saltos,
    COALESCE(r.anuncios, 0) AS anuncios
INTO dbo.actividad_usuarios
FROM dbo.usuarios AS u
LEFT JOIN recuentos AS r
    ON r.usuario_id = u.usuario_id;

SELECT *
FROM dbo.actividad_usuarios
ORDER BY usuario_id;
```
![ejer9](images/ejer9temptables.png)

## EJERCICIO 10

```sql
DROP TABLE IF EXISTS dbo.organigrama_plano;

WITH organigrama AS (
    SELECT
        empleado_id,
        nombre,
        puesto,
        0 AS nivel,
        CAST(nombre AS nvarchar(1000)) AS ruta
    FROM dbo.empleados
    WHERE jefe_id IS NULL

    UNION ALL

    SELECT
        e.empleado_id,
        e.nombre,
        e.puesto,
        o.nivel + 1,
        CAST(o.ruta + ' > ' + e.nombre AS nvarchar(1000))
    FROM dbo.empleados AS e
    INNER JOIN organigrama AS o
        ON e.jefe_id = o.empleado_id
)
SELECT
    empleado_id,
    nombre,
    puesto,
    nivel,
    ruta
INTO dbo.organigrama_plano
FROM organigrama;

SELECT
    nivel,
    COUNT(*) AS empleados
FROM dbo.organigrama_plano
GROUP BY nivel
ORDER BY nivel;


SELECT
    nombre,
    puesto,
    nivel
FROM dbo.organigrama_plano
WHERE ruta LIKE '%Raúl Benet%'
ORDER BY nivel, nombre;

```
![ejer10](images/ejer10temptables.png)

## EJERCICIO 11

```sql
DROP TABLE IF EXISTS dbo.personas_por_pais;

SELECT
    u.pais,
    CAST('Usuario' AS nvarchar(10)) AS tipo,
    u.nombre_usuario AS nombre
INTO dbo.personas_por_pais
FROM dbo.usuarios AS u

UNION ALL

SELECT
    a.pais,
    CAST('Artista' AS nvarchar(10)),
    a.nombre
FROM dbo.artistas AS a;



SELECT
    pais,
    SUM(CASE WHEN tipo = 'Usuario' THEN 1 ELSE 0 END) AS usuarios,
    SUM(CASE WHEN tipo = 'Artista' THEN 1 ELSE 0 END) AS artistas
FROM dbo.personas_por_pais
GROUP BY pais
ORDER BY usuarios DESC, pais ASC;

```
![ejer11](images/ejer11temptables.png)

## EJERCICIO 12

```sql
DROP TABLE IF EXISTS dbo.foto_usuarios_plan;

SELECT
    plan_suscripcion,
    COUNT(*) AS usuarios
INTO dbo.foto_usuarios_plan
FROM dbo.usuarios
GROUP BY plan_suscripcion;

SELECT *
FROM dbo.foto_usuarios_plan
ORDER BY usuarios DESC;


BEGIN TRANSACTION;

UPDATE dbo.usuarios
SET plan_suscripcion = N'Premium'
WHERE nombre_usuario = N'nachox';

WITH recuento_actual AS (
    SELECT
        plan_suscripcion,
        COUNT(*) AS usuarios
    FROM dbo.usuarios
    GROUP BY plan_suscripcion
)
SELECT
    COALESCE(f.plan_suscripcion, a.plan_suscripcion) AS plan_suscripcion,
    COALESCE(f.usuarios, 0) AS usuarios_foto,
    COALESCE(a.usuarios, 0) AS usuarios_ahora
FROM dbo.foto_usuarios_plan AS f
FULL OUTER JOIN recuento_actual AS a
    ON a.plan_suscripcion = f.plan_suscripcion
WHERE COALESCE(f.usuarios, 0) <> COALESCE(a.usuarios, 0)
ORDER BY plan_suscripcion;

ROLLBACK;

```
![ejer12](images/ejer12temptables.png)

## EJERCICIO 13

```sql
DROP TABLE IF EXISTS dbo.ranking_artistas_nueva;

-- 1. Construir el ranking nuevo
SELECT
    a.artista_id,
    a.nombre AS artista,
    COUNT(r.reproduccion_id) AS reproducciones_validas,
    COUNT(DISTINCT r.usuario_id) AS oyentes
INTO dbo.ranking_artistas_nueva
FROM dbo.artistas AS a
LEFT JOIN dbo.canciones AS c
    ON c.artista_id = a.artista_id
LEFT JOIN dbo.reproducciones AS r
    ON r.cancion_id = c.cancion_id
   AND r.tipo_contenido = N'Canción'
   AND r.segundos_escuchados > 30
GROUP BY
    a.artista_id,
    a.nombre;

-- 2. Validar la tabla nueva
DECLARE @filas INT;
DECLARE @ids_repetidos INT;

SELECT @filas = COUNT(*)
FROM dbo.ranking_artistas_nueva;

SELECT @ids_repetidos = COUNT(*)
FROM (
    SELECT artista_id
    FROM dbo.ranking_artistas_nueva
    GROUP BY artista_id
    HAVING COUNT(*) > 1
) AS duplicados;

SELECT
    @filas AS filas,
    @ids_repetidos AS ids_repetidos;

IF @filas = 0 OR @ids_repetidos > 0
BEGIN
    ;THROW 50001, N'Ranking nuevo vacío o con identificadores repetidos.', 1;
END;

-- 3. Sustituir el ranking dentro de una transacción
BEGIN TRY
    BEGIN TRANSACTION;

    DROP TABLE IF EXISTS dbo.ranking_artistas;

    EXEC sys.sp_rename
        N'dbo.ranking_artistas_nueva',
        N'ranking_artistas';

    ALTER TABLE dbo.ranking_artistas
    ADD CONSTRAINT PK_ranking_artistas
        PRIMARY KEY (artista_id);

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;

-- Consultar el ranking
SELECT
    artista,
    reproducciones_validas,
    oyentes
FROM dbo.ranking_artistas
ORDER BY reproducciones_validas DESC, artista ASC;
```
![ejer13](images/ejer13temptables.png)

## STORED PROCEDURES

## EJERCICIO 1

```sql
CREATE OR ALTER PROCEDURE dbo.usp_usuarios_por_plan
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        plan_suscripcion,
        COUNT(*) AS usuarios
    FROM dbo.usuarios
    GROUP BY plan_suscripcion
    ORDER BY usuarios DESC;
END;
GO

EXEC dbo.usp_usuarios_por_plan;
```
![ejer1](images/ejer1procedures.png)

## EJERCICIO 2

```sql
CREATE OR ALTER PROCEDURE dbo.usp_canciones_de_artista
    @nombre_artista NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        c.titulo,
        c.duracion_seg,
        c.fecha_lanzamiento
    FROM dbo.canciones AS c
    INNER JOIN dbo.artistas AS a
        ON a.artista_id = c.artista_id
    WHERE a.nombre = @nombre_artista
    ORDER BY c.fecha_lanzamiento;
END;
GO

-- Consultar las canciones de MC Brisa
EXEC dbo.usp_canciones_de_artista
    @nombre_artista = 'MC Brisa';

-- Consultar un artista que no existe
EXEC dbo.usp_canciones_de_artista
    @nombre_artista = 'Los Planetas';
```
[ejer2](images/ejer2procedures.png)
## EJERCICIO 3

```sql
| Llamada | Qué ocurre | Motivo |
|---|---|---|
| **a)** | **Error `Msg 201`** | Falta `@hasta`, que es obligatorio y no tiene valor predeterminado. |
| **b)** | **Devuelve dos filas** | Los parámetros se pasan por nombre, por lo que pueden ir en cualquier orden. Se utiliza `@top = 3` y se filtra por `Familiar`. |
| **c)** | **Error `Msg 8114`** | Por posición, `N'Free'` se asigna a `@top`. SQL Server intenta convertirlo a entero y falla. |
| **d)** | **Error `Msg 119`** | Después de pasar un parámetro por nombre, todos los siguientes deben pasarse también por nombre. |
| **e)** | **Devuelve cero filas, sin error** | Las fechas están invertidas. El procedimiento del ejemplo no valida ese caso y el intervalo no encuentra reproducciones. |

La llamada c) se corrige indicando el plan por nombre:
EXEC dbo.usp_top_canciones
    '2026-09-16',
    '2026-09-23',
    @plan = 'Free';

La llamada d) se corrige nombrando también @hasta:
EXEC dbo.usp_top_canciones
    @desde = '2026-09-16',
    @hasta = '2026-09-23';
```
## EJERCICIO 4

```sql
CREATE OR ALTER PROCEDURE dbo.usp_altas_desde
    @desde DATE,
    @pais NVARCHAR(2) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        nombre_usuario,
        pais,
        plan_suscripcion,
        fecha_alta
    FROM dbo.usuarios
    WHERE fecha_alta >= @desde
      AND (@pais IS NULL OR pais = @pais)
    ORDER BY fecha_alta, nombre_usuario;
END;
GO

-- Altas desde el 01/01/2026, sin filtrar por país
EXEC dbo.usp_altas_desde
    @desde = '20260101';

-- Altas desde el 01/01/2026, solo de España
EXEC dbo.usp_altas_desde
    @desde = '20260101',
    @pais = 'ES';
```
![ejer4](images/ejer4procedures.png)

## EJERCICIO 5

```sql
CREATE OR ALTER PROCEDURE dbo.usp_actividad_usuario
    @nombre_usuario NVARCHAR(100),
    @reproducciones INT OUTPUT,
    @minutos DECIMAL(10,1) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        @reproducciones = COUNT(*),
        @minutos = CAST(
            COALESCE(SUM(r.segundos_escuchados), 0) / 60.0
            AS DECIMAL(10,1)
        )
    FROM dbo.reproducciones AS r
    INNER JOIN dbo.usuarios AS u
        ON u.usuario_id = r.usuario_id
    WHERE u.nombre_usuario = @nombre_usuario
      AND r.tipo_contenido = 'Canción'
      AND r.segundos_escuchados > 30;
END;
GO


DECLARE @reproducciones INT;
DECLARE @minutos DECIMAL(10,1);

EXEC dbo.usp_actividad_usuario
    @nombre_usuario = N'alexbeats',
    @reproducciones = @reproducciones OUTPUT,
    @minutos = @minutos OUTPUT;

SELECT @reproducciones AS reproducciones, @minutos AS minutos;

EXEC dbo.usp_actividad_usuario
    @nombre_usuario = 'vale_indie',
    @reproducciones = @reproducciones OUTPUT,
    @minutos = @minutos OUTPUT;

SELECT @reproducciones AS reproducciones, @minutos AS minutos;

EXEC dbo.usp_actividad_usuario
    @nombre_usuario = 'fantasma',
    @reproducciones = @reproducciones OUTPUT,
    @minutos = @minutos OUTPUT;

SELECT @reproducciones AS reproducciones, @minutos AS minutos;
```
![ejer5](images/ejer5procedures.png)

## EJERCICIO 6

```sql
CREATE OR ALTER PROCEDURE dbo.usp_segmento_usuario
    @nombre_usuario NVARCHAR(100),
    @desde DATE,
    @hasta DATE
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (
        SELECT 1
        FROM dbo.usuarios
        WHERE nombre_usuario = @nombre_usuario
    )
    BEGIN
        PRINT 'Usuario no encontrado: ' + @nombre_usuario;
        RETURN 1;
    END;

    DECLARE @minutos DECIMAL(10,1);
    DECLARE @segmento NVARCHAR(20);

    SELECT
        @minutos = CAST(
            COALESCE(SUM(r.segundos_escuchados), 0) / 60.0
            AS DECIMAL(10,1)
        )
    FROM dbo.reproducciones AS r
    INNER JOIN dbo.usuarios AS u
        ON u.usuario_id = r.usuario_id
    WHERE u.nombre_usuario = @nombre_usuario
      AND r.tipo_contenido = 'Canción'
      AND r.segundos_escuchados > 30
      AND r.fecha_hora >= @desde
      AND r.fecha_hora < @hasta;

    IF @minutos >= 10
        SET @segmento = 'Intensivo';
    ELSE IF @minutos >= 6
        SET @segmento = 'Habitual';
    ELSE IF @minutos > 0
        SET @segmento = 'Ocasional';
    ELSE
        SET @segmento = 'Sin actividad';

    SELECT
        @nombre_usuario AS nombre_usuario,
        @minutos AS minutos,
        @segmento AS segmento;

    RETURN 0;
END;
GO


DECLARE @codigo INT;

EXEC @codigo = dbo.usp_segmento_usuario
    @nombre_usuario = 'lucia.m',
    @desde = '20260916',
    @hasta = '20260923';

SELECT @codigo AS codigo_retorno;

EXEC @codigo = dbo.usp_segmento_usuario
    @nombre_usuario = 'marta_rock',
    @desde = '20260916',
    @hasta = '20260923';

SELECT @codigo AS codigo_retorno;

EXEC @codigo = dbo.usp_segmento_usuario
    @nombre_usuario = 'sofi.trap',
    @desde = '20260916',
    @hasta = '20260923';

SELECT @codigo AS codigo_retorno;

EXEC @codigo = dbo.usp_segmento_usuario
    @nombre_usuario = 'vale_indie',
    @desde = '20260916',
    @hasta = '20260923';

SELECT @codigo AS codigo_retorno;

EXEC @codigo = dbo.usp_segmento_usuario
    @nombre_usuario = 'fantasma',
    @desde = '20260916',
    @hasta = '20260923';

SELECT @codigo AS codigo_retorno;
```
![ejer6](images/ejer6procedures.png)
## EJERCICIO 7

```sql
CREATE OR ALTER PROCEDURE dbo.usp_cifras_por_dia
    @desde DATE,
    @hasta DATE
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @resultados TABLE (
        dia DATE,
        reproducciones INT,
        minutos DECIMAL(10,1)
    );

    DECLARE @dia DATE = @desde;
    DECLARE @dia_siguiente DATE;
    DECLARE @reproducciones INT;
    DECLARE @minutos DECIMAL(10,1);

    WHILE @dia < @hasta
    BEGIN
        SET @dia_siguiente = DATEADD(DAY, 1, @dia);

        EXEC dbo.usp_cifras_periodo
            @desde = @dia,
            @hasta = @dia_siguiente,
            @reproducciones = @reproducciones OUTPUT,
            @minutos = @minutos OUTPUT;

        INSERT INTO @resultados (dia, reproducciones, minutos)
        VALUES (
            @dia,
            COALESCE(@reproducciones, 0),
            COALESCE(@minutos, 0)
        );

        SET @dia = @dia_siguiente;
    END;

    SELECT
        dia,
        reproducciones,
        minutos
    FROM @resultados
    ORDER BY dia;
END;
GO

EXEC dbo.usp_cifras_por_dia
    @desde = '20260920',
    @hasta = '20260925';

```
![ejer7](images/ejer7procedures.png)

## EJERCICIO 8

El SELECT final devuelve estas cuatro filas:
paso	texto
1	inicio
4	en el CATCH
6	¿y esta?
7	fin del script


La explicación es:
- Paso 1: se inserta correctamente.
- Paso 2: falla porque texto es NOT NULL. El error es 515, y la ejecución salta al CATCH.
- Paso 3: no se ejecuta porque estaba después del fallo dentro del TRY.
- Paso 4: se inserta en el CATCH.
- Paso 5: no se inserta porque el error no es 2627 —clave duplicada—, sino 515.
- Paso 6: se inserta porque el IF sin BEGIN ... END solo controla la instrucción inmediatamente siguiente, que es la del paso 5.
- Paso 7: se inserta porque, al terminar el CATCH, el script continúa.
Si se añade THROW; justo antes de END CATCH;:
Se vuelve a lanzar el error original 515 y se interrumpe el lote. No se ejecutan el paso 7 ni el SELECT final.
Las filas 1, 4 y 6 ya insertadas permanecen en #pasos, puesto que el script no utiliza una transacción explícita que las deshaga.

## EJERCICIO 9

```sql
CREATE OR ALTER PROCEDURE dbo.usp_alta_artista
    @nombre NVARCHAR(100),
    @pais NVARCHAR(2),
    @genero NVARCHAR(100),
    @artista_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    SET @artista_id = NULL;

    DECLARE @genero_id INT;

    SELECT @genero_id = genero_id
    FROM dbo.generos
    WHERE nombre = @genero;

    IF @genero_id IS NULL
    BEGIN
        THROW 50010, 'El género indicado no existe.', 1;
    END;

    IF EXISTS (
        SELECT 1
        FROM dbo.artistas
        WHERE nombre = @nombre
    )
    BEGIN
        THROW 50011, 'Ya existe un artista con ese nombre.', 1;
    END;

    SELECT @artista_id = COALESCE(MAX(artista_id), 0) + 1
    FROM dbo.artistas;

    INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
    VALUES (@artista_id, @nombre, @pais, @genero_id);
END;
GO

-- 1. Género inexistente: error 50010
DECLARE @id INT;

EXEC dbo.usp_alta_artista
    @nombre = 'Aurora Boreal',
    @pais = 'ES',
    @genero = 'Synthwave',
    @artista_id = @id OUTPUT;
GO

-- 2. Alta correcta: identificador esperado 10
DECLARE @id INT;

EXEC dbo.usp_alta_artista
    @nombre = 'Aurora Boreal',
    @pais = 'ES',
    @genero = 'House',
    @artista_id = @id OUTPUT;

SELECT @id AS artista_id;

SELECT artista_id, nombre, pais, genero_id
FROM dbo.artistas
WHERE artista_id = @id;
GO

-- 3. Nombre ya existente: error 50011
DECLARE @id INT;

EXEC dbo.usp_alta_artista
    @nombre = 'Aurora Boreal',
    @pais = 'ES',
    @genero = 'House',
    @artista_id = @id OUTPUT;
GO

-- Limpieza del artista creado
DELETE FROM dbo.artistas
WHERE nombre = 'Aurora Boreal';

```
![ejer9](images/ejer9procedures.png)

## EJERCICIO 11

```sql
CREATE OR ALTER PROCEDURE dbo.usp_refrescar_resumen_diario
    @desde DATE,
    @hasta DATE
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @log_id INT;
    DECLARE @filas INT;

    -- Fuera de la transacción: conservar el registro si falla la carga
    INSERT INTO dbo.log_cargas (proceso, inicio, estado)
    VALUES (
        N'usp_refrescar_resumen_diario',
        SYSDATETIME(),
        N'En curso'
    );

    SET @log_id = SCOPE_IDENTITY();

    BEGIN TRY
        -- Dentro del TRY para que el error también quede registrado
        IF @desde IS NULL OR @hasta IS NULL OR @desde >= @hasta
        BEGIN
            THROW 50001,
                N'Periodo no válido: @desde debe ser anterior a @hasta.',
                1;
        END;

        BEGIN TRANSACTION;

        DELETE FROM dbo.resumen_diario
        WHERE dia >= @desde
          AND dia < @hasta;

        INSERT INTO dbo.resumen_diario (
            dia,
            reproducciones,
            minutos
        )
        SELECT
            CAST(fecha_hora AS DATE),
            COUNT(*),
            CAST(
                SUM(segundos_escuchados) / 60.0
                AS DECIMAL(10,1)
            )
        FROM dbo.reproducciones
        WHERE tipo_contenido = N'Canción'
          AND segundos_escuchados > 30
          AND fecha_hora >= @desde
          AND fecha_hora < @hasta
        GROUP BY CAST(fecha_hora AS DATE);

        -- Guardarlo inmediatamente después del INSERT
        SET @filas = @@ROWCOUNT;

        UPDATE dbo.log_cargas
        SET fin = SYSDATETIME(),
            filas_insertadas = @filas,
            estado = 'OK',
            mensaje_error = NULL
        WHERE log_id = @log_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        -- Después del ROLLBACK para conservar el registro del error
        UPDATE dbo.log_cargas
        SET fin = SYSDATETIME(),
            filas_insertadas = NULL,
            estado = 'Error',
            mensaje_error = ERROR_MESSAGE()
        WHERE log_id = @log_id;

        THROW;
    END CATCH;
END;
GO


-- Periodo correcto: del 16 al 22 de septiembre
EXEC dbo.usp_refrescar_resumen_diario
    @desde = '20260916',
    @hasta = '20260923';
GO

-- Periodo incorrecto: error 50001
EXEC dbo.usp_refrescar_resumen_diario
    @desde = '20260923',
    @hasta = '20260916';
GO

SELECT TOP (2)
    proceso,
    filas_insertadas,
    estado,
    mensaje_error
FROM dbo.log_cargas
ORDER BY log_id DESC;
```

## EJERCICIO 12

Un fragmento es idempotente si repetirlo deja los datos igual que ejecutarlo una sola vez, suponiendo que los datos de origen no cambian.
Fragmento	¿Idempotente?	Segunda ejecución y solución
A	No; debe corregirse	Intenta insertar otra vez los mismos días. Si dia es clave primaria, falla por duplicados; si no tiene restricción única, duplica las filas. Se arregla borrando y reconstruyendo el periodo dentro de una transacción.
B	No; debe corregirse	Vuelve a sumar 5 segundos: las canciones quedan con 10 segundos más respecto al valor inicial. Hay que asignar la duración definitiva o registrar que la corrección ya se aplicó.
C	Sí	Vuelve a asignar 'PR', por lo que el país permanece igual.
D	Sí	Las filas anteriores al límite ya se borraron; la segunda ejecución no encuentra esas filas.
E	No; no debe corregirse	Inserta otro registro de log, con otro inicio. Es correcto: cada ejecución debe dejar su propio rastro.


Corrección de A:
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    DELETE FROM dbo.resumen_diario
    WHERE dia >= '20260916'
      AND dia < '20260923';

    INSERT INTO dbo.resumen_diario (
        dia, reproducciones, oyentes, minutos
    )
    SELECT
        CAST(fecha_hora AS date),
        COUNT(*),
        COUNT(DISTINCT usuario_id),
        CAST(SUM(segundos_escuchados) / 60.0 AS decimal(8,1))
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
      AND fecha_hora >= '20260916'
      AND fecha_hora < '20260923'
    GROUP BY CAST(fecha_hora AS date);

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;

Corrección de B: usar las duraciones definitivas proporcionadas por el sello:
-- Ejemplo de estructura: sustituir por los valores reales
UPDATE dbo.canciones
SET duracion_seg = @duracion_corregida
WHERE cancion_id = @cancion_id;

## EJERCICIO 13

```sql
DROP TABLE IF EXISTS dbo.rechazos_altas;

CREATE TABLE dbo.rechazos_altas (
    log_id         INT          NOT NULL,
    usuario_id     INT          NULL,
    nombre_usuario NVARCHAR(50)  NULL,
    motivo         NVARCHAR(60)  NOT NULL
);
GO

CREATE OR ALTER PROCEDURE dbo.usp_cargar_usuarios
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @log_id INT;
    DECLARE @leidas INT = 0;
    DECLARE @insertadas INT = 0;
    DECLARE @rechazadas INT = 0;

    -- 1. Registrar el inicio fuera de la transacción
    INSERT INTO dbo.log_cargas (proceso, inicio, estado)
    VALUES ('usp_cargar_usuarios', SYSDATETIME(), 'En curso');

    SET @log_id = SCOPE_IDENTITY();

    BEGIN TRY
        -- Contar las filas originales, incluidos los duplicados
        SELECT @leidas = COUNT(*)
        FROM dbo.stg_usuarios_2309;

        -- 2. Quitar duplicados exactos y usuarios existentes
        SELECT DISTINCT
            s.usuario_id,
            s.nombre_usuario,
            s.email,
            s.pais,
            s.plan_suscripcion,
            s.fecha_alta
        INTO #altas
        FROM dbo.stg_usuarios_2309 AS s
        WHERE NOT EXISTS (
            SELECT 1
            FROM dbo.usuarios AS u
            WHERE u.usuario_id = s.usuario_id
        );

        -- Normalizar el plan
        UPDATE #altas
        SET plan_suscripcion = 'Familiar'
        WHERE plan_suscripcion = 'Family';

        -- Validar en el orden solicitado
        SELECT
            usuario_id,
            nombre_usuario,
            email,
            pais,
            plan_suscripcion,
            fecha_alta,
            CAST(
                CASE
                    WHEN NULLIF(LTRIM(RTRIM(email)), N'') IS NULL
                        THEN 'Email vacío'
                    WHEN plan_suscripcion IS NULL
                      OR plan_suscripcion NOT IN (
                          'Free', N'Premium', N'Familiar'
                      )
                        THEN 'Plan no reconocido'
                    ELSE NULL
                END
                AS NVARCHAR(60)
            ) AS motivo
        INTO #validadas
        FROM #altas;

        -- 3. Guardar rechazos y altas como una sola operación
        BEGIN TRANSACTION;

        INSERT INTO dbo.rechazos_altas (
            log_id, usuario_id, nombre_usuario, motivo
        )
        SELECT
            @log_id, usuario_id, nombre_usuario, motivo
        FROM #validadas
        WHERE motivo IS NOT NULL;

        SET @rechazadas = @@ROWCOUNT;

        INSERT INTO dbo.usuarios (
            usuario_id,
            nombre_usuario,
            email,
            pais,
            plan_suscripcion,
            fecha_alta
        )
        SELECT
            usuario_id,
            nombre_usuario,
            email,
            pais,
            plan_suscripcion,
            fecha_alta
        FROM #validadas
        WHERE motivo IS NULL;

        SET @insertadas = @@ROWCOUNT;

        -- 4. Registrar el resultado correcto
        UPDATE dbo.log_cargas
        SET fin = SYSDATETIME(),
            filas_leidas = @leidas,
            filas_insertadas = @insertadas,
            filas_rechazadas = @rechazadas,
            estado = 'OK',
            mensaje_error = NULL
        WHERE log_id = @log_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        UPDATE dbo.log_cargas
        SET fin = SYSDATETIME(),
            filas_leidas = @leidas,
            filas_insertadas = 0,
            filas_rechazadas = 0,
            estado = 'Error',
            mensaje_error = ERROR_MESSAGE()
        WHERE log_id = @log_id;

        THROW;
    END CATCH;
END;
GO



EXEC dbo.usp_cargar_usuarios;
EXEC dbo.usp_cargar_usuarios;

-- Últimas dos ejecuciones, mostradas de la antigua a la reciente
SELECT
    proceso,
    filas_leidas,
    filas_insertadas,
    filas_rechazadas,
    estado
FROM (
    SELECT TOP (2)
        log_id,
        proceso,
        filas_leidas,
        filas_insertadas,
        filas_rechazadas,
        estado
    FROM dbo.log_cargas
    WHERE proceso = 'usp_cargar_usuarios'
    ORDER BY log_id DESC
) AS ultimas
ORDER BY log_id;

-- Rechazos de ambas ejecuciones
SELECT
    log_id,
    usuario_id,
    nombre_usuario,
    motivo
FROM dbo.rechazos_altas
ORDER BY log_id, usuario_id;

SELECT COUNT(*) AS usuarios
FROM dbo.usuarios;

-- Limpieza solicitada
DELETE FROM dbo.usuarios
WHERE usuario_id > 10;
```

## EJERCICIOS TRIGGERS

## EJERCICIO 1

```sql
DROP TABLE IF EXISTS dbo.altas_artistas;

CREATE TABLE dbo.altas_artistas (
    artista_id INT NOT NULL,
    nombre NVARCHAR(100) NOT NULL,
    fecha_alta DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE OR ALTER TRIGGER dbo.trg_artistas_alta
ON dbo.artistas
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.altas_artistas (artista_id, nombre)
    SELECT artista_id, nombre
    FROM inserted;
END;
GO

-- Dos artistas en una sola instrucción
INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
VALUES
    (10, N'Aurora Boreal', N'ES', 11),
    (11, N'Trío Magnético', N'MX', 9);

SELECT artista_id, nombre, fecha_alta
FROM dbo.altas_artistas
ORDER BY artista_id;

-- Borrar los artistas
DELETE FROM dbo.artistas
WHERE artista_id IN (10, 11);

-- Comprobar que el registro de altas permanece
SELECT artista_id, nombre, fecha_alta
FROM dbo.altas_artistas
ORDER BY artista_id;

-- Borrar el trigger
DROP TRIGGER IF EXISTS dbo.trg_artistas_alta;
```
![ejer1](images/ejer1trigger.png)

## EJERCICIO 2

```sql
El aviso aparece en a, b y e: tres veces.
Instrucción	¿Aparece el aviso?	Explicación
a)	Sí	Es un UPDATE sobre canciones, aunque asigne el mismo valor que ya tenía.
b)	Sí	El trigger se dispara aunque el UPDATE no encuentre ninguna fila. inserted y deleted estarán vacías.
c)	No	Es un INSERT y el trigger solo está definido para UPDATE y DELETE.
d)	No; da error	La canción 103 tiene filas relacionadas que impiden borrarla por una clave foránea. Al fallar el borrado, no se ejecuta el trigger AFTER.
e)	Sí	Borra correctamente la canción 116, creada en c), y dispara el trigger.
f)	No	Modifica artistas, pero el trigger pertenece a canciones.
```
![ejer2](images/ejer2triggers.png)

## EJERCICIO 3

```sql
En un UPDATE, deleted contiene las filas anteriores e inserted las posteriores, aunque el valor no cambie.
Instrucción	filas_inserted	filas_deleted
a)	4	4
b)	0	0
c)	2	0
d)	1	1
e)	10	10


En b) el trigger se dispara, aunque no existan usuarios con identificador mayor que 10.
Tabla y trigger de comprobación:
DROP TABLE IF EXISTS dbo.conteo_trigger;

CREATE TABLE dbo.conteo_trigger (
    filas_inserted INT NOT NULL,
    filas_deleted INT NOT NULL
);
GO

CREATE OR ALTER TRIGGER dbo.trg_usuarios_conteo
ON dbo.usuarios
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.conteo_trigger (filas_inserted, filas_deleted)
    SELECT
        (SELECT COUNT(*) FROM inserted),
        (SELECT COUNT(*) FROM deleted);
END;
GO

Pruebas independientes, deshaciendo cada operación:
-- a)
BEGIN TRANSACTION;

UPDATE dbo.usuarios
SET pais = 'ES'
WHERE pais = 'ES';

SELECT * FROM dbo.conteo_trigger;

ROLLBACK TRANSACTION;
GO

-- b)
BEGIN TRANSACTION;

DELETE FROM dbo.usuarios
WHERE usuario_id > 10;

SELECT * FROM dbo.conteo_trigger;

ROLLBACK TRANSACTION;
GO

-- c)
BEGIN TRANSACTION;

INSERT INTO dbo.usuarios (
    usuario_id, nombre_usuario, email,
    pais, plan_suscripcion, fecha_alta
)
VALUES
    (11, N'teo.bass', N'teo.bass@mail.com',
     'ES', N'Free', '20260924'),
    (12, N'ines_wave', N'ines.wave@mail.com',
     'CO', N'Premium', '20260924');

SELECT * FROM dbo.conteo_trigger;

ROLLBACK TRANSACTION;
GO

-- d)
BEGIN TRANSACTION;

UPDATE dbo.usuarios
SET plan_suscripcion = N'Premium'
WHERE plan_suscripcion = N'Free'
  AND pais = 'MX';

SELECT * FROM dbo.conteo_trigger;

ROLLBACK TRANSACTION;
GO

-- e)
BEGIN TRANSACTION;

UPDATE dbo.usuarios
SET email = email;

SELECT * FROM dbo.conteo_trigger;

ROLLBACK TRANSACTION;
GO

-- Limpieza
DROP TRIGGER IF EXISTS dbo.trg_usuarios_conteo;
DROP TABLE IF EXISTS dbo.conteo_trigger;

El ROLLBACK también deshace la fila registrada por el trigger, porque este se ejecuta dentro de la misma transacción. Por eso cada prueba consulta únicamente su propio conteo y después deja los datos en el punto de partida.
```

## EJERCICIO 4

```sql
DROP TABLE IF EXISTS dbo.historial_puestos;

CREATE TABLE dbo.historial_puestos (
    cambio_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    empleado_id INT NOT NULL,
    puesto_anterior NVARCHAR(50) NOT NULL,
    puesto_nuevo NVARCHAR(50) NOT NULL,
    fecha_cambio DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE OR ALTER TRIGGER dbo.trg_empleados_historial_puestos
ON dbo.empleados
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.historial_puestos (
        empleado_id,
        puesto_anterior,
        puesto_nuevo
    )
    SELECT
        i.empleado_id,
        d.puesto,
        i.puesto
    FROM inserted AS i
    INNER JOIN deleted AS d
        ON d.empleado_id = i.empleado_id
    WHERE i.puesto <> d.puesto;
END;
GO

-- Promoción de los dos Data Engineer
UPDATE dbo.empleados
SET puesto = 'Senior Data Engineer'
WHERE puesto = 'Data Engineer';

-- Cambio de jefe: no modifica el puesto
UPDATE dbo.empleados
SET jefe_id = 2
WHERE nombre = 'Carmen Lozano';

-- Mismo puesto: no hay cambio real
UPDATE dbo.empleados
SET puesto = puesto;

SELECT
    empleado_id,
    puesto_anterior,
    puesto_nuevo
FROM dbo.historial_puestos
ORDER BY empleado_id;

-- Limpieza y restauración
DROP TRIGGER IF EXISTS dbo.trg_empleados_historial_puestos;

UPDATE dbo.empleados
SET puesto = 'Data Engineer'
WHERE empleado_id IN (5, 6);

UPDATE dbo.empleados
SET jefe_id = 4
WHERE empleado_id = 7;
```
![ejer4](images/ejer4trigger.png)

## EJERCICIO 5

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (44, 1, 103, '2026-09-23T08:00:00',
     176, 'Móvil', 'Canción');

SELECT cancion_id, total
FROM dbo.contador_canciones
WHERE cancion_id = 103; 


INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES (44, 1, 103, '2026-09-23 08:00', 176, N'Móvil', N'Canción');

INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(45, 4, 103,  '2026-09-23 09:00', 176, N'Móvil',      N'Canción'),
(46, 6, 103,  '2026-09-23 09:30', 176, N'Smart TV',   N'Canción'),
(47, 3, 108,  '2026-09-23 10:00', 167, N'Escritorio', N'Canción'),
(48, 5, NULL, '2026-09-23 10:05', 30,  N'Móvil',      N'Anuncio');

INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (44, 1, 103, '2026-09-23T08:00:00',
     176, N'Móvil', N'Canción');

SELECT cancion_id, total
FROM dbo.contador_canciones
WHERE cancion_id = 103;

SELECT cancion_id FROM inserted


CREATE OR ALTER TRIGGER dbo.trg_reproducciones_contador
ON dbo.reproducciones
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE c
    SET c.total = c.total + i.cantidad
    FROM dbo.contador_canciones AS c
    INNER JOIN (
        SELECT
            cancion_id,
            COUNT(*) AS cantidad
        FROM inserted
        WHERE cancion_id IS NOT NULL
        GROUP BY cancion_id
    ) AS i
        ON i.cancion_id = c.cancion_id;
END;
GO

-- Repetir el lote que falló
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (45, 4, 103, '2026-09-23T09:00:00',
     176, N'Móvil', N'Canción'),
    (46, 6, 103, '2026-09-23T09:30:00',
     176, N'Smart TV', N'Canción'),
    (47, 3, 108, '2026-09-23T10:00:00',
     167, N'Escritorio', N'Canción'),
    (48, 5, NULL, '2026-09-23T10:05:00',
     30, N'Móvil', N'Anuncio');

SELECT cancion_id, total
FROM dbo.contador_canciones
WHERE cancion_id IN (103, 108)
ORDER BY cancion_id;

DROP TRIGGER IF EXISTS dbo.trg_reproducciones_contador;
DROP TABLE IF EXISTS dbo.contador_canciones;
```
![ejer5](images/ejer5triggers.png)

## EJERCICIO 6

```sql
DROP TABLE IF EXISTS dbo.aud_artistas;

CREATE TABLE dbo.aud_artistas (
    auditoria_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    operacion CHAR(1) NOT NULL CHECK (operacion IN ('I', 'U', 'D')),
    artista_id INT NOT NULL,
    nombre NVARCHAR(100) NOT NULL,
    fecha DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    usuario_bd NVARCHAR(128) NOT NULL DEFAULT USER_NAME()
);
GO

CREATE OR ALTER TRIGGER dbo.trg_artistas_auditoria
ON dbo.artistas
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM inserted)
    BEGIN
        IF EXISTS (SELECT 1 FROM deleted)
        BEGIN
            -- UPDATE: guardar el nombre nuevo
            INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
            SELECT 'U', artista_id, nombre
            FROM inserted;
        END
        ELSE
        BEGIN
            -- INSERT: guardar el nombre nuevo
            INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
            SELECT 'I', artista_id, nombre
            FROM inserted;
        END;
    END
    ELSE
    BEGIN
        -- DELETE: guardar el nombre anterior
        INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
        SELECT 'D', artista_id, nombre
        FROM deleted;
    END;
END;
GO

-- Pruebas
INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
VALUES
    (10, 'Aurora Boreal', 'ES', 11),
    (11, 'Trío Magnético', 'MX', 9);

UPDATE dbo.artistas
SET nombre = 'Aurora Boreal & Cía'
WHERE artista_id = 10;

UPDATE dbo.artistas
SET pais = 'PT'
WHERE artista_id = 999;

DELETE FROM dbo.artistas
WHERE artista_id IN (10, 11);

SELECT operacion, artista_id, nombre
FROM dbo.aud_artistas
ORDER BY operacion, artista_id;

-- Limpieza
DROP TRIGGER IF EXISTS dbo.trg_artistas_auditoria;
```
![ejer6](images/ejercicio6triggers.png)

## EJERCICIO 7

```sql
CREATE OR ALTER TRIGGER dbo.trg_reproducciones_fecha_alta
ON dbo.reproducciones
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        INNER JOIN dbo.usuarios AS u
            ON u.usuario_id = i.usuario_id
        WHERE i.fecha_hora < u.fecha_alta
    )
    BEGIN
        THROW 50130,
            N'Hay reproducciones anteriores a la fecha de alta de su usuario.',
            1;
    END;
END;
GO

-- a) Fecha anterior al alta de pau.synth
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (44, 9, 103, '2026-09-20T10:00:00',
     176, 'Web', 'Canción');
GO

SELECT COUNT(*) AS filas FROM dbo.reproducciones;
GO

-- b) Una de las tres filas tiene una fecha incorrecta
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (44, 6, 101, '2026-09-23T09:00:00',
     185, 'Smart TV', 'Canción'),
    (45, 10, 113, '2026-09-20T23:50:00',
     158, 'Móvil', 'Canción'),
    (46, 2, 107, '2026-09-23T10:00:00',
     198, 'Web', 'Canción');
GO

SELECT COUNT(*) AS filas FROM dbo.reproducciones;
GO

-- c) Las dos filas tienen fechas correctas
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora,
     segundos_escuchados, dispositivo, tipo_contenido)
VALUES
    (44, 6, 101, '2026-09-23T09:00:00',
     185, 'Smart TV', 'Canción'),
    (46, 2, 107, '2026-09-23T10:00:00',
     198, 'Web', 'Canción');
GO

SELECT COUNT(*) AS filas FROM dbo.reproducciones;
```
![ejer7](images/ejer7triggers.png)

## EJERCICIO 8

```sql
| Regla | Solución | Por qué |
|---|---|---|
| **a)** Segundos no negativos | **Restricción `CHECK`** | Comprueba que el valor de la columna sea mayor o igual que cero. |
| **b)** Emails sin duplicados | **Restricción `UNIQUE`** | Impide que dos usuarios tengan el mismo email. |
| **c)** Artista existente | **Restricción `FOREIGN KEY`** | Garantiza que el artista referenciado por la canción exista en `artistas`. |
| **d)** Reproducción posterior o igual al alta | **Trigger** | Debe comparar la fecha de la reproducción con un dato de otra tabla: el alta del usuario. |
| **e)** Plan permitido | **Restricción `CHECK`** | Limita el valor a `Free`, `Premium` o `Familiar`. |
| **f)** Auditar cambios de país | **Trigger** | Detecta el cambio y escribe su fecha y autor en una tabla de historial. |
| **g)** Reducción máxima del 10 % | **Trigger** | Necesita comparar la duración anterior con la nueva, mediante `deleted` e `inserted`. |
| **h)** Título obligatorio | **Restricción `NOT NULL`** | Impide que el título sea `NULL`. Si también debe impedir texto vacío o solo espacios, se añade un `CHECK`. |
```

## EJERCICIO 9

```sql
a) Con transacción explícita
La consulta devuelve:
transacciones_abiertas	artistas
0	9


Aurora Boreal se inserta dentro de la transacción. Después, la reproducción dispara el error 50130 del trigger y se deshace toda la transacción, incluida el alta de Aurora.
El error interrumpe el lote: no se insertan Trío Magnético ni se ejecuta el COMMIT. La consulta posterior al GO sí se ejecuta.
b) Sin transacción explícita
La consulta devuelve:
artistas
10


En el modo habitual de autocommit, cada instrucción tiene su propia transacción:
- Aurora Boreal se inserta y queda confirmada.
- La reproducción falla y se deshace su inserción.
- Trío Magnético no se inserta porque el error interrumpe el resto del lote.
Después de comprobar ambos apartados, limpia los artistas de prueba:
DELETE FROM dbo.artistas
WHERE artista_id > 9;

c) Capturar los detalles del error
BEGIN TRY
    INSERT INTO dbo.reproducciones (
        reproduccion_id,
        usuario_id,
        cancion_id,
        fecha_hora,
        segundos_escuchados,
        dispositivo,
        tipo_contenido
    )
    VALUES (
        47,
        9,
        103,
        '2026-09-20T10:00:00',
        176,
        N'Web',
        N'Canción'
    );
END TRY
BEGIN CATCH
    SELECT
        ERROR_NUMBER() AS numero_error,
        ERROR_PROCEDURE() AS objeto,
        ERROR_MESSAGE() AS mensaje;
END CATCH;

ERROR_PROCEDURE() identifica el trigger donde se lanzó el error, aunque la instrucción que inició la operación fuera un INSERT.
```
![ejer9](images/ejer9triggers.png)

## EJERCICIO 10

```sql
a) El primer lote falla con el error 547: Family y Premiun incumplen el CHECK. Se rechaza la instrucción completa, incluida la fila válida de Teo, y quedan 0 filas en altas_web.
b) Trigger INSTEAD OF INSERT
El trigger sustituye la inserción original: normaliza los planes, clasifica las filas y guarda cada una en la tabla correspondiente.
CREATE OR ALTER TRIGGER dbo.trg_altas_web_entrada
ON dbo.altas_web
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    -- Normalizar los planes recibidos
    SELECT
        email,
        pais,
        CASE plan_suscripcion
            WHEN N'Family' THEN N'Familiar'
            WHEN N'Gratis' THEN N'Free'
            ELSE plan_suscripcion
        END AS plan_suscripcion,
        fecha_registro
    INTO #normalizadas
    FROM inserted;

    -- Clasificar cada fila, dando prioridad al plan incorrecto
    SELECT
        n.email,
        n.pais,
        n.plan_suscripcion,
        n.fecha_registro,
        CAST(
            CASE
                WHEN n.plan_suscripcion NOT IN (
                    N'Free', N'Premium', N'Familiar'
                )
                    THEN N'Plan no reconocido'
                WHEN EXISTS (
                    SELECT 1
                    FROM dbo.altas_web AS a
                    WHERE a.email = n.email
                )
                    THEN N'Email ya registrado'
                ELSE NULL
            END AS NVARCHAR(60)
        ) AS motivo
    INTO #clasificadas
    FROM #normalizadas AS n;

    INSERT INTO dbo.altas_web_rechazadas (
        email, pais, plan_suscripcion, motivo
    )
    SELECT
        email, pais, plan_suscripcion, motivo
    FROM #clasificadas
    WHERE motivo IS NOT NULL;

    INSERT INTO dbo.altas_web (
        email, pais, plan_suscripcion, fecha_registro
    )
    SELECT
        email, pais, plan_suscripcion, fecha_registro
    FROM #clasificadas
    WHERE motivo IS NULL;
END;
GO

c) Repetir el primer lote e insertar el segundo
INSERT INTO dbo.altas_web (email, pais, plan_suscripcion)
VALUES
    (N'teo.bass@mail.com',  'ES', N'Free'),
    (N'ines.wave@mail.com', 'CO', N'Family'),
    (N'rober.mx@mail.com',  'MX', N'Premiun');

INSERT INTO dbo.altas_web (email, pais, plan_suscripcion)
VALUES
    (N'teo.bass@mail.com', 'ES', N'Premium'),
    (N'lola.pop@mail.com', 'ES', N'Gratis');

SELECT email, pais, plan_suscripcion
FROM dbo.altas_web
ORDER BY email;

SELECT email, pais, plan_suscripcion, motivo
FROM dbo.altas_web_rechazadas
ORDER BY email;
```

## EJERCICIO 11

```sql
DROP TABLE IF EXISTS dbo.log_vistas;

CREATE TABLE dbo.log_vistas (
    cambio_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    fecha DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    usuario_bd NVARCHAR(128) NOT NULL DEFAULT USER_NAME(),
    evento NVARCHAR(100) NOT NULL,
    vista NVARCHAR(128) NULL
);
GO

CREATE OR ALTER TRIGGER trg_ddl_vistas
ON DATABASE
AFTER CREATE_VIEW, ALTER_VIEW, DROP_VIEW
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @datos XML = EVENTDATA();

    INSERT INTO dbo.log_vistas (evento, vista)
    VALUES (
        @datos.value(
            '(/EVENT_INSTANCE/EventType)[1]', 'nvarchar(100)'
        ),
        @datos.value(
            '(/EVENT_INSTANCE/ObjectName)[1]', 'nvarchar(128)'
        )
    );
END;
GO

-- Pruebas
CREATE VIEW dbo.v_prueba_ddl
AS
SELECT usuario_id, nombre_usuario
FROM dbo.usuarios;
GO

CREATE OR ALTER VIEW dbo.v_prueba_ddl
AS
SELECT usuario_id, nombre_usuario, pais
FROM dbo.usuarios;
GO

DROP VIEW dbo.v_prueba_ddl;
GO

SELECT cambio_id, usuario_bd, evento, vista
FROM dbo.log_vistas
ORDER BY cambio_id;

b) Si se borra dbo.log_vistas
La siguiente creación de una vista dispararía el trigger, pero su INSERT fallaría porque la tabla no existe, normalmente con error 208: «El nombre de objeto 'dbo.log_vistas' no es válido».
Como el trigger participa en la misma transacción que la operación DDL, la creación se desharía y la vista no quedaría creada.
c) Borrar el trigger
DROP TRIGGER IF EXISTS trg_ddl_vistas ON DATABASE;
```
![ejer11](images/ejer11triggers.png)

## EJERCICIO 12
A
```sql
SELECT
    name,
    OBJECT_NAME(parent_id) AS sobre,
    is_disabled
FROM sys.triggers
WHERE parent_id = OBJECT_ID(N'dbo.reproducciones');
```

B

```sql
DISABLE TRIGGER dbo.trg_reproducciones_fecha_alta
ON dbo.reproducciones;

SELECT
    name,
    OBJECT_NAME(parent_id) AS sobre,
    is_disabled
FROM sys.triggers
WHERE parent_id = OBJECT_ID(N'dbo.reproducciones')
  AND name = N'trg_reproducciones_fecha_alta';
```
![ejer12b](images/ejer12btriggers.png)

C

```sql
INSERT INTO dbo.reproducciones (
    reproduccion_id, usuario_id, cancion_id, fecha_hora,
    segundos_escuchados, dispositivo, tipo_contenido
)
VALUES
    (51, 6, 102, '2026-08-15T21:00:00',
     201, N'Smart TV', N'Canción'),
    (52, 10, 103, '2026-09-10T18:00:00',
     176, N'Móvil', N'Canción');
```

D

```sql
ENABLE TRIGGER dbo.trg_reproducciones_fecha_alta
ON dbo.reproducciones;

SELECT
    name,
    OBJECT_NAME(parent_id) AS sobre,
    is_disabled
FROM sys.triggers
WHERE parent_id = OBJECT_ID(N'dbo.reproducciones')
  AND name = N'trg_reproducciones_fecha_alta';
```
![ejer12d](images/ejer12dtriggers.png)

E 
```sql
SELECT
    r.reproduccion_id,
    u.nombre_usuario,
    r.fecha_hora,
    u.fecha_alta
FROM dbo.reproducciones AS r
INNER JOIN dbo.usuarios AS u
    ON u.usuario_id = r.usuario_id
WHERE r.fecha_hora < u.fecha_alta
ORDER BY r.reproduccion_id;
```
![ejer12e](images/ejer12etriggers.png)

F
Garantías y registro del mantenimiento
Este trigger comprueba las nuevas inserciones mientras está activo. No revisa el histórico al reactivarse y, al estar definido solo para INSERT, tampoco protege frente a cambios posteriores mediante UPDATE.
Una restricción expresa una regla que el motor comprueba en las operaciones correspondientes. Al reactivar una restricción CHECK o una clave foránea, se puede exigir también la validación de los datos existentes mediante WITH CHECK. Reactivarla sin validar no garantiza que el histórico cumpla la regla. Esta comparación concreta entre dos tablas no se resuelve con un CHECK convencional.
Deberían quedar anotados la autorización de Raúl, el motivo de la excepción, quién realizó la carga, las fechas de desactivación y reactivación, los registros cargados y el resultado de la comprobación posterior. Mientras el trigger está desactivado, otras inserciones también quedan sin esa protección.

Limpieza
```sql
DELETE FROM dbo.reproducciones
WHERE reproduccion_id > 43;

DROP TRIGGER IF EXISTS dbo.trg_reproducciones_fecha_alta;
```