# Práctica 8: subconsultas, CTE y vistas en SQL Server

Ejemplos, ejercicios y caso de estudio sobre un catálogo musical y sus reproducciones.

## Índice

1. [Ejemplos de subconsultas y CTE](#1-ejemplos-de-subconsultas-y-cte)
2. [Ejercicios de subconsultas y CTE](#2-ejercicios-de-subconsultas-y-cte)
3. [Creación de vistas](#3-creación-de-vistas)
4. [Ejercicios de vistas](#4-ejercicios-de-vistas)
5. [Caso de estudio](#5-caso-de-estudio)

## 1. Ejemplos de subconsultas y CTE

### Ejemplo 1. Subconsulta escalar en `WHERE`

> **Pregunta de negocio:** ¿Qué canciones del catálogo duran más que la media?

**Paso 1.** Resolver la pregunta interna por separado:

```sql
SELECT AVG(duracion_seg) FROM dbo.canciones;
```

Devuelve **232**. 

Ojo: la media real es 232,2, pero `AVG` sobre una columna `int` devuelve un `int` y trunca los decimales.

**Paso 2.** Usar ese valor dentro de la consulta principal:

```sql
SELECT titulo, duracion_seg
FROM dbo.canciones
WHERE duracion_seg > (SELECT AVG(duracion_seg) FROM dbo.canciones)
ORDER BY duracion_seg DESC;
```

**Salida esperada:**

| titulo | duracion_seg |
| --- | --- |
| Fábrica 4AM | 412 |
| Marea Alta | 356 |
| Latido | 330 |
| Forja | 305 |
| Corriente Alterna | 234 |

![alt text](image.png)

![Ejemplo1](images/ejemplo1.png)

### Ejemplo 2. Subconsulta escalar en `SELECT`

> **Pregunta de negocio:** para las canciones de Luna Roja (artista 1), ¿Cuánto se desvía su duración de la media del catálogo?

```sql
SELECT titulo,
       duracion_seg,
       (SELECT AVG(duracion_seg) FROM dbo.canciones) AS media_catalogo,
       duracion_seg - (SELECT AVG(duracion_seg) FROM dbo.canciones) AS diferencia
FROM dbo.canciones
WHERE artista_id = 1;
```

**Salida esperada:**

| titulo | duracion_seg | media_catalogo | diferencia |
| --- | --- | --- | --- |
| Verano en Bucle | 185 | 232 | -47 |
| Neón | 201 | 232 | -31 |

> Para obtener la media con decimales basta con forzar un tipo decimal: `AVG(duracion_seg * 1.0)` devuelve **232.200000**. En ingeniería de datos este truncamiento silencioso es una fuente clásica de errores en informes.

![ejemplo2](images/ejemplo2.png)

### Ejemplo 3. Subconsulta de lista con `IN` (y subconsultas anidadas)

**Pregunta de negocio:** Marketing quiere enviar una notificación a los usuarios que han escuchado alguna canción de **Nébula**.

**Paso 1.** La consulta más interna obtiene el `artista_id` de Nébula (5).
**Paso 2.** La siguiente obtiene las canciones de ese artista (108, 109, 114).
**Paso 3.** La siguiente obtiene los usuarios que han reproducido alguna de esas canciones.
**Paso 4.** La consulta externa muestra los datos de esos usuarios.

```sql
SELECT nombre_usuario, plan_suscripcion
FROM dbo.usuarios
WHERE usuario_id IN (
    SELECT usuario_id
    FROM dbo.reproducciones
    WHERE cancion_id IN (
        SELECT cancion_id
        FROM dbo.canciones
        WHERE artista_id = (SELECT artista_id FROM dbo.artistas WHERE nombre = N'Nébula')
    )
)
ORDER BY nombre_usuario;
```

**Salida esperada:**

| nombre_usuario | plan_suscripcion |
| --- | --- |
| alexbeats | Premium |
| lucia.m | Premium |
| sofi.trap | Familiar |

> `IN` elimina duplicados de forma natural: alexbeats ha escuchado varias veces a Nébula, pero aparece una sola vez. Con un `JOIN` habría que añadir `DISTINCT`.

![Ejemplo3](images/ejemplo3.png)

### Ejemplo 4. Tabla derivada en `FROM`

**Pregunta de negocio:** ¿qué usuarios han reproducido 5 o más canciones?

**Paso 1.** La tabla derivada `t` calcula cuántas canciones ha reproducido cada usuario.
**Paso 2.** La consulta externa trata `t` como una tabla más: la une con `usuarios` y filtra.

```sql
SELECT u.nombre_usuario, u.plan_suscripcion, t.num_reproducciones
FROM (
    SELECT usuario_id, COUNT(*) AS num_reproducciones
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
    GROUP BY usuario_id
) AS t
JOIN dbo.usuarios AS u ON u.usuario_id = t.usuario_id
WHERE t.num_reproducciones >= 5
ORDER BY t.num_reproducciones DESC, u.nombre_usuario;
```

**Salida esperada:**

| nombre_usuario | plan_suscripcion | num_reproducciones |
| --- | --- | --- |
| alexbeats | Premium | 6 |
| juanpi | Premium | 5 |
| sofi.trap | Familiar | 5 |

![Ejemplo4](images/ejemplo4.png)

### Ejemplo 5. Subconsulta correlacionada

**Pregunta de negocio:** Para cada usuario, ¿cuál fue su última reproducción?

**Paso 1.** Para cada fila `r` de la consulta externa, la subconsulta busca la fecha máxima **de ese mismo usuario** (`r2.usuario_id = r.usuario_id`).
**Paso 2.** Solo se quedan las filas cuya fecha coincide con esa fecha máxima.

```sql
SELECT u.nombre_usuario, r.fecha_hora, c.titulo
FROM dbo.reproducciones AS r
JOIN dbo.usuarios AS u ON u.usuario_id = r.usuario_id
LEFT JOIN dbo.canciones AS c ON c.cancion_id = r.cancion_id
WHERE r.fecha_hora = (
    SELECT MAX(r2.fecha_hora)
    FROM dbo.reproducciones AS r2
    WHERE r2.usuario_id = r.usuario_id
)
ORDER BY r.fecha_hora;
```

**Salida esperada:**

| nombre_usuario | fecha_hora | titulo |
| --- | --- | --- |
| sofi.trap | 2026-09-18 20:03:00 | Perreo Lunar |
| dani_dj | 2026-09-19 02:15:00 | Fábrica 4AM |
| lucia.m | 2026-09-19 11:00:00 | Diamantes Rotos |
| nachox | 2026-09-19 13:40:00 | Perreo Lunar |
| alexbeats | 2026-09-20 09:05:00 | Perreo Lunar |
| juanpi | 2026-09-20 10:30:00 | Rimas de Barrio |
| marta_rock | 2026-09-20 18:01:00 | Corriente Alterna |

> `vale_indie` no aparece porque no tiene reproducciones. Conceptualmente, la subconsulta se evalúa una vez por cada fila externa; el optimizador suele reescribirla de forma eficiente, pero en tablas grandes conviene revisar el plan de ejecución (lo veremos en la Sesión 13).

![Ejemplo 5](images/ejemplo5.png)

### Ejemplo 6. `EXISTS`

**Pregunta de negocio:** ¿qué artistas han publicado al menos una canción en 2026?

```sql
SELECT a.nombre, a.pais
FROM dbo.artistas AS a
WHERE EXISTS (
    SELECT 1
    FROM dbo.canciones AS c
    WHERE c.artista_id = a.artista_id
      AND c.fecha_lanzamiento >= '2026-01-01'
)
ORDER BY a.nombre;
```

**Salida esperada:**

| nombre | pais |
| --- | --- |
| DJ Coral | CO |
| Los Voltios | AR |
| Luna Roja | ES |
| MC Brisa | PR |
| Nébula | MX |

> `EXISTS` se detiene en cuanto encuentra la primera fila que cumple la condición. No le importa cuántas canciones haya: solo si hay alguna.

![Ejemplo6](images/ejemplo6.png)

### Ejemplo 7. La trampa de `NOT IN` con valores `NULL`

**Pregunta de negocio:** ¿Qué canciones del catálogo no se han reproducido nunca?

**Paso 1.** El primer intento con `NOT IN`:

```sql
SELECT cancion_id, titulo
FROM dbo.canciones
WHERE cancion_id NOT IN (SELECT cancion_id FROM dbo.reproducciones);
```

**Salida:** 0 filas. Sin error y sin aviso.

**Paso 2.** Entender por qué. La subconsulta devuelve también los `NULL` de los anuncios. `NOT IN (101, 103, NULL, ...)` equivale a `cancion_id <> 101 AND cancion_id <> 103 AND cancion_id <> NULL ...`, y cualquier comparación con `NULL` da `UNKNOWN`. Como la condición completa nunca llega a ser `TRUE`, no se devuelve ninguna fila.

**Paso 3.** La versión correcta con `NOT EXISTS`, que no se ve afectada por los `NULL`:

```sql
SELECT c.cancion_id, c.titulo
FROM dbo.canciones AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.cancion_id = c.cancion_id
);
```

**Salida esperada:**

| cancion_id | titulo |
| --- | --- |
| 114 | Sin Cobertura |
| 115 | Latido |

> **Regla práctica:** para “lo que no está en”, usa `NOT EXISTS`. Si usas `NOT IN`, filtra los nulos dentro de la subconsulta (`WHERE cancion_id IS NOT NULL`). Este fallo es especialmente peligroso en pipelines porque no rompe nada: simplemente deja de cargar datos.

![Ejemplo 7](images/ejemplo7.png)

### Ejemplo 8. `NOT EXISTS` como anti-join para la carga incremental

**Contexto de ingeniería de datos:** el lote del 21/09 está en `stg_reproducciones`. La app reenvía a veces filas que ya se cargaron (las 32 y 33). Hay que cargar solo las nuevas y que la carga pueda repetirse sin duplicar.

**Paso 1.** Identificar las filas del staging que aún no están en destino:

```sql
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
)
ORDER BY s.reproduccion_id;
```

**Salida esperada:**

| reproduccion_id | usuario_id | cancion_id | fecha_hora |
| --- | --- | --- | --- |
| 34 | 6 | 113 | 2026-09-21 08:00:00 |
| 35 | 4 | 114 | 2026-09-21 18:30:00 |
| 36 | 3 | 110 | 2026-09-21 21:00:00 |
| 37 | 5 | NULL | 2026-09-21 22:00:00 |
| 38 | 5 | 104 | 2026-09-21 22:01:00 |

**Paso 2.** Convertir esa consulta en la carga:

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora,
       s.segundos_escuchados, s.dispositivo, s.tipo_contenido
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
);
```

**Salida esperada (pestaña Messages de SSMS):** `(5 rows affected)`. La tabla `reproducciones` pasa de 33 a 38 filas.

**Paso 3.** Ejecutar la misma carga una segunda vez: `(0 rows affected)`. La carga es **idempotente**: repetirla no duplica datos. Este patrón es la base de la carga incremental que automatizaremos en las próximas sesiones.

> **A partir de aquí, todos los ejemplos y ejercicios asumen que esta carga ya se ha realizado** (38 reproducciones).

![Ejemplo8](images/ejemplo8.png)

### Ejemplo 10. Transformación de datos con CTE y subconsultas

```sql
--CTE

WITH limpias AS (          -- 1. Limpiar: solo reproducciones válidas
    SELECT cancion_id, segundos_escuchados
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
),
enriquecidas AS (          -- 2. Enriquecer: añadir el género
    SELECT l.segundos_escuchados, g.nombre AS genero
    FROM limpias AS l
    JOIN dbo.canciones AS c ON c.cancion_id = l.cancion_id
    JOIN dbo.generos   AS g ON g.genero_id  = c.genero_id
),
agregadas AS (             -- 3. Agregar: totales por género
    SELECT genero,
           COUNT(*) AS reproducciones,
           CAST(SUM(segundos_escuchados) / 60.0 AS decimal(6,1)) AS minutos
    FROM enriquecidas
    GROUP BY genero
)
SELECT genero, reproducciones, minutos
FROM agregadas
ORDER BY minutos DESC, genero;

-- SUBCONSULTA

SELECT a.genero, a.reproducciones, a.minutos
FROM (
    -- 3. Agregar: totales por género
    SELECT e.genero,
           COUNT(*) AS reproducciones,
           CAST(
               SUM(e.segundos_escuchados) / 60.0
               AS decimal(6,1)
           ) AS minutos
    FROM (
        -- 2. Enriquecer: añadir el género
        SELECT l.segundos_escuchados,
               g.nombre AS genero
        FROM (
            -- 1. Limpiar: solo reproducciones válidas
            SELECT cancion_id, segundos_escuchados
            FROM dbo.reproducciones
            WHERE tipo_contenido = N'Canción'
              AND segundos_escuchados >= 30
        ) AS l
        JOIN dbo.canciones AS c
            ON c.cancion_id = l.cancion_id
        JOIN dbo.generos AS g
            ON g.genero_id = c.genero_id
    ) AS e
    GROUP BY e.genero
) AS a
ORDER BY a.minutos DESC, a.genero;
```

![Ejemplo 10](images/ejemplo10ctes.png)

### Ejemplo 11. Jerarquía de géneros con una CTE recursiva
```sql
WITH arbol AS (
    SELECT genero_id, nombre, genero_padre_id,
           0 AS nivel,
           CAST(nombre AS nvarchar(200)) AS ruta
    FROM dbo.generos
    WHERE genero_padre_id IS NULL

    UNION ALL

    SELECT g.genero_id, g.nombre, g.genero_padre_id,
           a.nivel + 1,
           CAST(a.ruta + N' > ' + g.nombre AS nvarchar(200))
    FROM dbo.generos AS g
    JOIN arbol AS a ON g.genero_padre_id = a.genero_id
)
SELECT genero_id, nombre, nivel, ruta
FROM arbol
ORDER BY ruta;
```
Aquí cambia la situación: este CTE es recursivo, porque dentro de su definición consulta al propio arbol:
JOIN arbol AS a ON g.genero_padre_id = a.genero_id

No puedes sustituirlo directamente por una subconsulta normal, porque una subconsulta no puede referenciarse a sí misma para recorrer un número desconocido de niveles.

## 2. Ejercicios de subconsultas y CTE

### Ejercicio 1

```sql
SELECT c.titulo, c.duracion_seg
FROM dbo.canciones AS c
WHERE c.duracion_seg > (
    SELECT MAX(c2.duracion_seg)
    FROM dbo.canciones AS c2
    JOIN dbo.artistas AS a
        ON a.artista_id = c2.artista_id
    WHERE a.nombre = N'Luna Roja'
)
ORDER BY c.duracion_seg DESC;
```

![Ejercicio1](images/ejercicio1.png)

### Ejercicio 2

```sql
SELECT titulo 
FROM canciones as c
where c.cancion_id IN( 
SELECT r.cancion_id  FROM dbo.reproducciones AS r where dispositivo = 'Smart TV' 
)
ORDER BY titulo ASC
```

![Ejercicio 2](images/ejercicio2.png)

### Ejercicio 3

```sql
SELECT a.nombre 
FROM artistas as a
where NOT EXISTS (
SELECT c.artista_id FROM dbo.canciones as c
where c.artista_id=a.artista_id)
```

![Ejercicio 3](images/ejercicio3.png)

### Ejercicio 4

```sql
SELECT u.nombre_usuario,u.plan_suscripcion
FROM usuarios AS u
where EXISTS
(SELECT r.cancion_id FROM dbo.reproducciones AS r
where r.usuario_id=u.usuario_id and r.cancion_id is NULL)
ORDER BY u.nombre_usuario

```

![Ejercicio4](images/ejercicio4.png)

### Ejercicio 5
```sql
--Subconsulta
SELECT u.nombre_usuario,t.reproducciones_validas
FROM(
SELECT usuario_id, COUNT(*) as reproducciones_validas
FROM dbo.reproducciones
where tipo_contenido='Canción'
and segundos_escuchados >30
GROUP BY usuario_id
) as t
INNER JOIN dbo.usuarios as u
ON u.usuario_id=t.usuario_id
where reproducciones_validas>=4
ORDER BY t.reproducciones_validas DESC,u.nombre_usuario

-- CTEs
WITH validas AS (
SELECT usuario_id, COUNT(*) as reproducciones_validas
FROM dbo.reproducciones
where tipo_contenido='Canción'
and segundos_escuchados >30
GROUP BY usuario_id
)

SELECT u.nombre_usuario,validas.reproducciones_validas

FROM validas
INNER JOIN dbo.usuarios as u
ON u.usuario_id=validas.usuario_id
where reproducciones_validas>=4
ORDER BY validas.reproducciones_validas DESC,u.nombre_usuario
```

![Ejercicio 5](images/ejercicio5.png)

### Ejercicio 6

```sql
SELECT c.titulo,
(SELECT COUNT(*) FROM dbo.reproducciones as r 
where r.cancion_id=c.cancion_id) as total_reproducciones
FROM dbo.canciones as c
LEFT JOIN dbo.artistas AS a
ON a.artista_id=c.artista_id
where a.nombre IN ('Nébula','DJ Coral')
GROUP BY c.titulo,c.cancion_id
ORDER BY total_reproducciones DESC,c.titulo
```

![ejercicio6](images/ejercicio6.png)

### Ejercicio 7

```sql
SELECT c.titulo
FROM dbo.canciones as c
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    JOIN dbo.usuarios AS u 
    ON u.usuario_id = r.usuario_id
    WHERE u.plan_suscripcion = N'Free' 
    and r.cancion_id=c.cancion_id
)
ORDER BY c.titulo

```

![ejercicio7](images/ejercicio7.png)

### Ejercicio 8

```sql
SELECT * FROM stg_usuarios as stgu where NOT EXISTS
(SELECT u.usuario_id FROM dbo.usuarios as u
WHERE stgu.usuario_id=u.usuario_id)

INSERT INTO usuarios(usuario_id,nombre_usuario,email,pais,plan_suscripcion,fecha_alta)
SELECT * FROM stg_usuarios as stgu where NOT EXISTS
(SELECT u.usuario_id FROM dbo.usuarios as u
WHERE stgu.usuario_id=u.usuario_id)
```

![Ejercicio 8](images/ejericio8.png)

### Ejercicio 9
```sql
WITH limpias AS (
    
    SELECT usuario_id, segundos_escuchados
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
),
enriquecidas AS (
    
    SELECT u.pais,
           u.plan_suscripcion,
           l.segundos_escuchados
    FROM limpias AS l
    JOIN dbo.usuarios AS u
        ON u.usuario_id = l.usuario_id
),
agregadas AS (
    
    SELECT pais,
           plan_suscripcion,
           COUNT(*) AS reproducciones,
           CAST(
               SUM(segundos_escuchados) / 60.0
               AS decimal(10,1)
           ) AS minutos
    FROM enriquecidas
    GROUP BY pais, plan_suscripcion
)
SELECT pais, plan_suscripcion, reproducciones, minutos
FROM agregadas
ORDER BY minutos DESC;
```

![Ejer9](images/ejercicio9.png)

### Ejercicio 10

```sql
WITH organigrama AS (
    
    SELECT empleado_id,
           nombre,
           puesto,
           0 AS nivel,
           CAST(nombre AS nvarchar(500)) AS ruta
    FROM dbo.empleados
    WHERE jefe_id IS NULL

    UNION ALL

   
    SELECT e.empleado_id,
           e.nombre,
           e.puesto,
           o.nivel + 1 AS nivel,
           CAST(o.ruta + N' > ' + e.nombre AS nvarchar(500)) AS ruta
    FROM dbo.empleados AS e
    JOIN organigrama AS o
        ON e.jefe_id = o.empleado_id
)
SELECT nombre, puesto, nivel, ruta
FROM organigrama
ORDER BY ruta;
```

![Ejer10](images/ejercicio10.png)

### Ejercicio 11

```sql
WITH generos_urbanos AS (
    
    SELECT genero_id, nombre
    FROM dbo.generos
    WHERE nombre = 'Urbano'

    UNION ALL

  
    SELECT g.genero_id, g.nombre
    FROM dbo.generos AS g
    JOIN generos_urbanos AS gu
        ON g.genero_padre_id = gu.genero_id
)
SELECT c.titulo,
       gu.nombre AS genero,
       a.nombre AS artista
FROM generos_urbanos AS gu
JOIN dbo.canciones AS c
    ON c.genero_id = gu.genero_id
JOIN dbo.artistas AS a
    ON a.artista_id = c.artista_id
ORDER BY genero, c.titulo;
```

![Ejer11](images/ejercicio11.png)

### Ejercicio 12

```sql
WITH organigrama as (
SELECT empleado_id,nombre,puesto,0 as nivel

FROM empleados 
   

UNION ALL

SELECT 
e2.empleado_id,e2.nombre,e2.puesto,o.nivel+1
FROM dbo.empleados as e2
INNER JOIN organigrama as o
ON o.empleado_id=e2.jefe_id

)
SELECT nombre,puesto,nivel FROM organigrama
where nivel>0
group by puesto,nombre,nivel
ORDER BY nivel,nombre
```

![Ejer12](images/ejercicio12.png)

## 3. Creación de vistas

### Vista que centraliza una regla de negocio

```sql
CREATE OR ALTER VIEW dbo.vw_reproducciones_validas
AS
SELECT reproduccion_id, usuario_id, cancion_id, fecha_hora,
       segundos_escuchados, dispositivo
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
  AND segundos_escuchados >= 30;
GO
```

### Vista que oculta columnas sensibles
```sql
CREATE OR ALTER VIEW dbo.vw_usuarios_directorio
AS
SELECT usuario_id, nombre_usuario, pais, plan_suscripcion, fecha_alta
FROM dbo.usuarios;
GO

SELECT usuario_id, nombre_usuario, plan_suscripcion, fecha_alta
FROM dbo.vw_usuarios_directorio
WHERE pais = 'ES'
ORDER BY fecha_alta;
```

### Vista sobre vista: reproducciones enriquecidas

```sql
CREATE OR ALTER VIEW dbo.vw_reproducciones_detalle
AS
SELECT v.reproduccion_id,
       v.fecha_hora,
       u.usuario_id,
       u.nombre_usuario,
       u.pais            AS pais_usuario,
       u.plan_suscripcion,
       c.titulo,
       a.nombre          AS artista,
       g.nombre          AS genero,
       v.dispositivo,
       v.segundos_escuchados
FROM dbo.vw_reproducciones_validas AS v
JOIN dbo.usuarios  AS u ON u.usuario_id = v.usuario_id
JOIN dbo.canciones AS c ON c.cancion_id = v.cancion_id
JOIN dbo.artistas  AS a ON a.artista_id = c.artista_id
JOIN dbo.generos   AS g ON g.genero_id  = c.genero_id;
GO
```

### Vista con agregación: indicadores por canción

```sql
CREATE OR ALTER VIEW dbo.vw_kpi_cancion
AS
SELECT c.cancion_id,
       c.titulo,
       a.nombre                     AS artista,
       c.fecha_lanzamiento,
       COUNT(v.reproduccion_id)     AS reproducciones_validas,
       COUNT(DISTINCT v.usuario_id) AS oyentes,
       CAST(COALESCE(SUM(v.segundos_escuchados), 0) / 60.0 AS decimal(6,1)) AS minutos
FROM dbo.canciones AS c
JOIN dbo.artistas AS a ON a.artista_id = c.artista_id
LEFT JOIN dbo.vw_reproducciones_validas AS v ON v.cancion_id = c.cancion_id
GROUP BY c.cancion_id, c.titulo, a.nombre, c.fecha_lanzamiento;
GO
```

### Vista con CTE recursiva: género principal de cada subgénero

```sql
CREATE OR ALTER VIEW dbo.vw_genero_principal
AS
WITH arbol AS (
    SELECT genero_id, genero_id AS raiz_id
    FROM dbo.generos
    WHERE genero_padre_id = (SELECT genero_id FROM dbo.generos WHERE genero_padre_id IS NULL)

    UNION ALL

    SELECT g.genero_id, a.raiz_id
    FROM dbo.generos AS g
    JOIN arbol AS a ON g.genero_padre_id = a.genero_id
)
SELECT a.genero_id,
       g.nombre AS genero,
       r.nombre AS genero_principal
FROM arbol AS a
JOIN dbo.generos AS g ON g.genero_id = a.genero_id
JOIN dbo.generos AS r ON r.genero_id = a.raiz_id;
GO

SELECT genero_id, genero, genero_principal
FROM dbo.vw_genero_principal
ORDER BY genero_principal, genero;
```

### Una vista de filas y el efecto de WITH CHECK OPTION

```sql
CREATE OR ALTER VIEW dbo.vw_usuarios_free
AS
SELECT usuario_id, nombre_usuario, pais, plan_suscripcion, fecha_alta
FROM dbo.usuarios
WHERE plan_suscripcion = N'Free'
WITH CHECK OPTION;
GO

UPDATE dbo.vw_usuarios_free
SET plan_suscripcion = N'Premium'
WHERE nombre_usuario = N'nachox';
```

### Vistas con SCHEMABINDING y vistas materializadas (indexadas)

```sql
CREATE OR ALTER VIEW esquema.nombre_vista
WITH SCHEMABINDING                 -- va antes de AS
AS
SELECT t.columna1, t.columna2      -- lista explícita de columnas
FROM esquema.tabla AS t;           -- nombres de dos partes
GO

-- Vista indexada (materializada)
DROP VIEW IF EXISTS esquema.vw_ix_nombre;
GO

CREATE VIEW esquema.vw_ix_nombre
WITH SCHEMABINDING
AS
SELECT clave,
       COUNT_BIG(*)         AS filas,
       SUM(columna_no_nula) AS total
FROM esquema.tabla
GROUP BY clave;
GO

CREATE UNIQUE CLUSTERED INDEX IX_vw_ix_nombre
    ON esquema.vw_ix_nombre (clave);
GO

-- Leerla usando el resultado guardado
SELECT clave, filas, total
FROM esquema.vw_ix_nombre WITH (NOEXPAND);
```

## 4. Ejercicios de vistas

### Ejercicio 1

```sql
CREATE OR ALTER VIEW dbo.vw_anuncios AS

SELECT r.tipo_contenido,r.usuario_id,r.fecha_hora,r.dispositivo 

FROM dbo.reproducciones as r

WHERE r.tipo_contenido='Anuncio'
GO

SELECT va.dispositivo,COUNT(va.tipo_contenido) as anuncios,COUNT(va.usuario_id) as usuarios
FROM dbo.vw_anuncios as va
GROUP BY va.dispositivo
ORDER BY anuncios DESC,va.dispositivo
```

![1vistas](images/ejer1vistas.png)

### Ejercicio 2

```sql
CREATE OR ALTER VIEW dbo.vw_usuarios_pago AS
SELECT u.usuario_id,u.nombre_usuario,u.pais,u.plan_suscripcion,u.fecha_alta

FROM usuarios as u 
where u.plan_suscripcion IN ('Premium','Familiar')

GO 

SELECT * FROM dbo.vw_usuarios_pago
ORDER BY fecha_alta
```

![ejer2](images/ejer2vistas.png)

### Ejercicio 3

```sql
CREATE OR ALTER VIEW dbo.vw_saltos AS

SELECT 
	reproduccion_id,
	usuario_id,
	cancion_id,
	fecha_hora,
	segundos_escuchados

FROM reproducciones where tipo_contenido='Canción'
and segundos_escuchados<30

GO

SELECT u.nombre_usuario,c.titulo,s.segundos_escuchados,s.fecha_hora

FROM dbo.vw_saltos as s
INNER JOIN dbo.usuarios as u
ON u.usuario_id=s.usuario_id
INNER JOIN dbo.canciones as c
ON c.cancion_id=s.cancion_id

GROUP BY u.nombre_usuario,c.titulo,s.segundos_escuchados,s.fecha_hora
ORDER BY s.fecha_hora

```

![ejer3](images/ejer3vistas.png)

### Ejercicio 4

```sql
CREATE OR ALTER VIEW dbo.vw_catalogo_detalle AS

SELECT 
c.titulo,c.cancion_id,a.nombre as artista,a.pais,g.nombre as genero,c.duracion_seg,CAST(ROUND(c.duracion_seg/60,1) AS DECIMAL (10,4)) as minutos
FROM dbo.canciones AS c
INNER JOIN dbo.artistas as a
ON a.artista_id=c.artista_id
INNER JOIN dbo.generos as g
ON g.genero_id = a.genero_id
INNER JOIN dbo.reproducciones as r
ON r.cancion_id=c.cancion_id
where a.pais='ES'

GO

SELECT * FROM dbo.vw_catalogo_detalle
GROUP BY titulo,cancion_id,artista,pais,genero,duracion_seg,minutos
ORDER BY titulo
```

![ejer4](images/ejer4vistas.png)

### Ejercicio 5

```sql
CREATE VIEW dbo.vw_canciones_por_dispositivo
AS
SELECT dispositivo, COUNT(*) as reproducciones
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
GROUP BY dispositivo

SELECT * FROM dbo.vw_canciones_por_dispositivo
ORDER BY reproducciones DESC;
```

![ejer5](images/ejer5vistas.png)

### Ejercicio 6

#### Apartado A
```sql
CREATE OR ALTER VIEW dbo.vw_kpi_usuario as

SELECT 
	u.usuario_id,
	u.nombre_usuario,
	u.plan_suscripcion,
	u.pais,
	COUNT(v.reproduccion_id) as reproducciones_validas,
	CAST(COALESCE(ROUND(v.segundos_escuchados/60.0,1),0) AS DECIMAL(10,4)) as minutos,
	MAX(v.fecha_hora) as ultima_reproduccion_valida
FROM dbo.usuarios as u
LEFT JOIN dbo.vw_reproducciones_validas as v
ON v.usuario_id=u.usuario_id
GROUP BY u.usuario_id,u.nombre_usuario,u.plan_suscripcion,u.pais,v.segundos_escuchados,v.fecha_hora

SELECT * FROM dbo.vw_kpi_usuario
where reproducciones_validas=0
```

![ejer6](images/ejer6vistas.png)

#### Apartado B

```sql
CREATE OR ALTER VIEW dbo.vw_kpi_usuario
AS
SELECT
    u.usuario_id,
    u.nombre_usuario,
    u.plan_suscripcion,
    u.pais,
    COUNT(v.reproduccion_id) AS reproducciones_validas,
    CAST(
        COALESCE(ROUND(SUM(v.segundos_escuchados) / 60.0, 1), 0)
        AS DECIMAL(10, 4)
    ) AS minutos,
    MAX(v.fecha_hora) AS ultima_reproduccion_valida
FROM dbo.usuarios AS u
LEFT JOIN dbo.vw_reproducciones_validas AS v
    ON v.usuario_id = u.usuario_id
GROUP BY
    u.usuario_id,
    u.nombre_usuario,
    u.plan_suscripcion,
    u.pais;
GO

SELECT
    nombre_usuario,
    plan_suscripcion,
    reproducciones_validas,
    minutos
FROM dbo.vw_kpi_usuario
WHERE plan_suscripcion IN (N'Premium', N'Familiar')
ORDER BY minutos DESC;
```

![ejer6B](images/ejer6vistas.png)

### Ejercicio 7

#### Apartado A
```sql
WITH organigrama AS (
   
    SELECT
        e.empleado_id,
        e.nombre,
        e.puesto,
        0 AS nivel
    FROM dbo.empleados AS e
    

    UNION ALL

    SELECT
        e2.empleado_id,
        e2.nombre,
        e2.puesto,
        o.nivel + 1
    FROM dbo.empleados AS e2
    INNER JOIN organigrama AS o
        ON e2.jefe_id = o.empleado_id
)
SELECT nombre, puesto, nivel
FROM organigrama
WHERE nivel > 2
ORDER BY nivel, nombre;
```

![Ejer7](images/ejer7vistasa.png)

#### Apartado B

```sql
WITH organigrama AS (
   
    SELECT
        e.empleado_id,
        e.nombre,
        e.puesto,
        0 AS nivel
    FROM dbo.empleados AS e
    

    UNION ALL

    SELECT
        e2.empleado_id,
        e2.nombre,
        e2.puesto,
        o.nivel + 1
    FROM dbo.empleados AS e2
    INNER JOIN organigrama AS o
        ON e2.jefe_id = o.empleado_id
)
SELECT nivel,COUNT(empleado_id) as empleados
FROM organigrama
group by nivel
```

![Ejer7](images/ejer7vistasb.png)

### Ejercicio 8

```sql
CREATE OR ALTER VIEW dbo.vw_canciones_2026
AS
SELECT c.artista_id,c.cancion_id,c.duracion_seg,c.fecha_lanzamiento,c.genero_id,c.titulo
FROM dbo.canciones as c
WHERE c.fecha_lanzamiento >= '2026-01-01'
WITH CHECK OPTION;
GO

BEGIN TRAN;
UPDATE dbo.vw_canciones_2026 SET duracion_seg = 170 WHERE titulo = N'Humo Violeta';
-- b)
UPDATE dbo.vw_canciones_2026 SET fecha_lanzamiento = '2025-12-15' WHERE titulo = N'Humo Violeta';
-- c)
UPDATE dbo.vw_canciones_2026 SET duracion_seg = 210 WHERE titulo = N'Neón';
-- d)
INSERT INTO dbo.vw_canciones_2026 (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento)
VALUES (116, N'Eco Antiguo', 9, 2, 190, '2025-10-01');
-- e)
INSERT INTO dbo.vw_canciones_2026 (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento)
VALUES (117, N'Primer Vuelo', 9, 2, 195, '2026-10-02');
```

![Ejer8Update](images/ejer8updateistas.png)

**Resultado después del `ROLLBACK`:**

![Ejer8despuesrollback](images/ejer8rollbacksvistas.png)

### Ejercicio 9

```sql
CREATE OR ALTER VIEW dbo.vw_canciones_2026
AS
SELECT c.artista_id,c.cancion_id,c.duracion_seg,c.fecha_lanzamiento,c.genero_id,c.titulo
FROM dbo.canciones as c
WHERE c.fecha_lanzamiento >= '2026-01-01'
WITH CHECK OPTION;
GO

BEGIN TRAN;
-- a)
UPDATE dbo.vw_catalogo_detalle SET duracion_seg = 205 WHERE titulo = N'Neón';
-- b)
UPDATE dbo.vw_catalogo_detalle
SET titulo = N'Neón (Remix)', artista = N'Luna Roja & DJ Coral'
WHERE titulo = N'Neón';
-- c)
UPDATE dbo.vw_catalogo_detalle SET duracion_min = 3.5 WHERE titulo = N'Neón';
-- d)
UPDATE dbo.vw_catalogo_detalle SET artista = N'Luna Roja Oficial' WHERE titulo = N'Neón';

select c.titulo,a.nombre,c.duracion_seg
FROM dbo.canciones as c
INNER JOIN dbo.artistas as a
ON a.artista_id=c.artista_id
where a.nombre='Luna Roja Oficial'

--ROLLBACK
```

![ejer9](images/ejer9vistas.png)

### Ejercicio 10

Te dejo los apartados resueltos para ejecutar en SSMS sobre SonoraDB. Los resultados indicados son los esperados del enunciado; no he ejecutado las consultas en tu base de datos.

#### Apartado a. Identificar los tres problemas y corregir la vista

Los tres problemas son:
1. SELECT * no está permitido con SCHEMABINDING: debes indicar las columnas explícitamente.
2. Falta el esquema de artistas: debes escribir dbo.artistas.
3. Se generan nombres de columna repetidos: ambas tablas tienen nombre y genero_id. Las columnas de una vista deben tener nombres únicos; seleccionamos las necesarias y usamos los alias artista y genero. Microsoft Learn

```sql
CREATE OR ALTER VIEW dbo.vw_artistas_ficha
WITH SCHEMABINDING
AS
SELECT
    a.artista_id,
    a.nombre AS artista,
    a.pais,
    g.nombre AS genero
FROM dbo.artistas AS a
INNER JOIN dbo.generos AS g
    ON g.genero_id = a.genero_id;
GO

SELECT artista, pais, genero
FROM dbo.vw_artistas_ficha
WHERE pais = N'ES'
ORDER BY artista;
```

La vista incluye el identificador, aunque la consulta final solo muestra las tres columnas solicitadas en la salida.

#### Apartado b. Intentar ampliar nombre

Ejecuta por separado:

```sql
ALTER TABLE dbo.artistas
ALTER COLUMN nombre NVARCHAR(150);
```

El cambio se rechaza porque la columna está utilizada por vistas con SCHEMABINDING. Esta opción protege la estructura de los objetos de los que depende la vista. Microsoft Learn
Si las dos vistas indicadas están creadas y enlazadas al esquema, aparecerá:
- Un Msg 5074 por vw_artistas_ficha.
- Otro Msg 5074 por vw_catalogo_canciones.
- Un Msg 4922, indicando que el ALTER TABLE no pudo completarse.
Aparecen dos vistas porque ambas utilizan dbo.artistas.nombre con enlace al esquema. Quitar el enlace de una sola no resolvería el bloqueo de la otra.

#### Apartado c. Consultar las vistas que dependen directamente de artistas

```sql
SELECT
    d.referencing_schema_name,
    d.referencing_entity_name
FROM sys.dm_sql_referencing_entities(
    N'dbo.artistas',
    N'OBJECT'
) AS d
INNER JOIN sys.views AS v
    ON v.object_id = d.referencing_id
ORDER BY d.referencing_entity_name;
```

La función encuentra objetos que hacen referencia a dbo.artistas; el JOIN con sys.views limita la salida a vistas. Microsoft Learn
Según las definiciones descritas en el ejercicio:

| Vista | ¿Impide el cambio de nombre? | Motivo |
| --- | --- | --- |
| vw_artistas_ficha | Sí | Usa la columna con SCHEMABINDING. |
| vw_catalogo_canciones | Sí | Usa la columna con SCHEMABINDING. |
| vw_catalogo_detalle | No | No tiene enlace al esquema. |
| vw_kpi_cancion | No | No tiene enlace al esquema. |
| vw_reproducciones_detalle | No | No tiene enlace al esquema. |

Depender de una tabla no implica bloquear cambios en su estructura. El bloqueo de este apartado corresponde a las vistas enlazadas al esquema que utilizan la columna afectada.
Puedes comprobar cuáles tienen enlace al esquema añadiendo esta columna:

```sql
SELECT
    d.referencing_schema_name,
    d.referencing_entity_name,
    m.is_schema_bound
FROM sys.dm_sql_referencing_entities(
    N'dbo.artistas',
    N'OBJECT'
) AS d
INNER JOIN sys.views AS v
    ON v.object_id = d.referencing_id
INNER JOIN sys.sql_modules AS m
    ON m.object_id = v.object_id
ORDER BY d.referencing_entity_name;
```

is_schema_bound = 1 significa que la vista utiliza SCHEMABINDING.

### Ejercicio 11

#### Apartado a. Explicar el fallo, corregir la vista y crear el índice

La vista puede crearse, pero el índice falla porque AVG no está permitido en una vista indexada. Además, al utilizar GROUP BY, debe incluir COUNT_BIG(*).
La solución consiste en guardar el conteo y la suma, y calcular después la media como suma ÷ conteo. Microsoft Learn

```sql
-- Opciones necesarias para crear y mantener vistas indexadas.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET ARITHABORT ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET NUMERIC_ROUNDABORT OFF;
GO

DROP VIEW IF EXISTS dbo.vw_ix_consumo_dispositivo;
GO

CREATE VIEW dbo.vw_ix_consumo_dispositivo
WITH SCHEMABINDING
AS
SELECT
    r.dispositivo,
    COUNT_BIG(*) AS reproducciones_validas,
    SUM(ISNULL(r.segundos_escuchados, 0)) AS segundos
FROM dbo.reproducciones AS r
WHERE r.tipo_contenido = N'Canción'
  AND r.segundos_escuchados >= 30
GROUP BY r.dispositivo;
GO

CREATE UNIQUE CLUSTERED INDEX IX_vw_ix_consumo_dispositivo
    ON dbo.vw_ix_consumo_dispositivo (dispositivo);
GO
```

Uso ISNULL dentro de SUM para que la expresión sumada no admita nulos, requisito de las vistas indexadas. Si la columna ya es NOT NULL, también puedes utilizar SUM(r.segundos_escuchados). Microsoft Learn
El índice es único porque el agrupamiento produce una sola fila por dispositivo.

#### Apartado b. Consultar con NOEXPAND

```sql
SELECT
    dispositivo,
    reproducciones_validas,
    CAST(segundos / 60.0 AS DECIMAL(10, 1)) AS minutos,
    CAST(
        segundos * 1.0 / reproducciones_validas
        AS DECIMAL(10, 1)
    ) AS media_segundos
FROM dbo.vw_ix_consumo_dispositivo WITH (NOEXPAND)
ORDER BY reproducciones_validas DESC, dispositivo;
```

- Minutos: segundos totales divididos entre 60.0.
- Media: segundos totales divididos entre reproducciones.
- DECIMAL(10,1): redondea el resultado a un decimal.
- NOEXPAND: indica que se consulte la vista mediante su índice materializado. Microsoft Learn
Salida esperada:

| dispositivo | reproducciones_validas | minutos | media_segundos |
| --- | --- | --- | --- |
| Móvil | 17 | 54.0 | 190.5 |
| Web | 7 | 25.9 | 221.7 |
| Escritorio | 4 | 21.5 | 321.8 |
| Smart TV | 4 | 12.1 | 181.5 |

#### Apartado c. Insertar dentro de una transacción y deshacer

En la misma sesión, conservando las opciones SET del apartado a):

```sql
BEGIN TRANSACTION;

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
    44,
    6,
    102,
    '2026-09-22T21:00:00',
    201,
    N'Smart TV',
    N'Canción'
);

SELECT
    dispositivo,
    reproducciones_validas,
    segundos
FROM dbo.vw_ix_consumo_dispositivo WITH (NOEXPAND)
WHERE dispositivo = N'Smart TV';

ROLLBACK TRANSACTION;

-- Comprobar que se ha recuperado el estado anterior.
SELECT
    dispositivo,
    reproducciones_validas,
    segundos
FROM dbo.vw_ix_consumo_dispositivo WITH (NOEXPAND)
WHERE dispositivo = N'Smart TV';
```

Este INSERT presupone que reproduccion_id admite introducir el identificador manualmente y que el 44 no existe.
Antes del ROLLBACK:

| dispositivo | reproducciones_validas | segundos |
| --- | --- | --- |
| Smart TV | 5 | 927 |

Después del ROLLBACK:

| dispositivo | reproducciones_validas | segundos |
| --- | --- | --- |
| Smart TV | 4 | 726 |

La vista indexada se actualiza automáticamente con el INSERT y vuelve al estado anterior con el ROLLBACK. El refresco del panel cada minuto afecta a cuándo el panel consulta los datos; la vista se mantiene al modificar la tabla. Microsoft Learn

## 5. Caso de estudio

### Requerimiento 1

```sql
CREATE OR ALTER VIEW dbo.vw_bi_hechos_reproduccion AS
WITH validas
AS(
SELECT r.reproduccion_id,r.fecha_hora,r.tipo_contenido,r.segundos_escuchados,r.usuario_id,r.cancion_id 

FROM reproducciones as r
where r.tipo_contenido='Canción'
and r.segundos_escuchados>30

)

SELECT v.reproduccion_id,CAST(v.fecha_hora AS DATE) as fecha,
v.fecha_hora,u.usuario_id,u.nombre_usuario,u.pais,u.plan_suscripcion,
c.titulo,a.nombre as artista,g.nombre,g.genero_padre_id,r.dispositivo,CAST(r.segundos_escuchados/60.0 AS decimal(4,1)) as minutos

FROM validas as v
INNER JOIN dbo.usuarios as u
ON u.usuario_id=v.usuario_id
INNER JOIN dbo.canciones AS c
ON c.cancion_id=v.cancion_id
INNER JOIN dbo.artistas AS a
ON a.artista_id=c.artista_id
INNER JOIN dbo.generos as g
ON g.genero_id=a.genero_id
INNER JOIN dbo.reproducciones as r
ON r.reproduccion_id=v.reproduccion_id

WHERE v.fecha_hora BETWEEN '2026-09-16' AND '2026-09-22'
GO

SELECT * FROM dbo.vw_bi_hechos_reproduccion where pais='ES'
```

![R1](images/requerimiento1.png)

### Requerimiento 2

```sql
CREATE OR ALTER VIEW dbo.vw_bi_kpi_diario AS

SELECT 
vhechos.usuario_id,COUNT(vhechos.reproduccion_id) as reproducciones_validas,SUM(vhechos.minutos) as minutos,vhechos.fecha
FROM dbo.vw_bi_hechos_reproduccion as vhechos
GROUP BY vhechos.fecha,vhechos.usuario_id
GO

SELECT * FROM dbo.vw_bi_kpi_diario 
where fecha='2026-09-16'
ORDER BY fecha
```

![r2](images/requerimineto2.png)

### Requerimiento 3

```sql
CREATE OR ALTER VIEW dbo.vw_bi_kpi_genero_principal
AS
WITH jerarquia_generos AS (
    -- Los cuatro géneros principales: hijos de Música.
    SELECT
        g.genero_id AS genero_principal_id,
        g.nombre AS genero_principal,
        g.genero_id
    FROM dbo.generos AS g
    INNER JOIN dbo.generos AS padre
        ON padre.genero_id = g.genero_padre_id
    WHERE padre.nombre = N'Música'

    UNION ALL

    -- Todos sus subgéneros, a cualquier profundidad.
    SELECT
        j.genero_principal_id,
        j.genero_principal,
        g.genero_id
    FROM dbo.generos AS g
    INNER JOIN jerarquia_generos AS j
        ON g.genero_padre_id = j.genero_id
)
SELECT
    j.genero_principal_id,
    j.genero_principal,
    COUNT(r.cancion_id) AS reproducciones_validas,
    COUNT(DISTINCT r.usuario_id) AS oyentes_distintos,
    CAST(
        COALESCE(SUM(CAST(r.segundos_escuchados AS bigint)), 0)
        / 60.0 AS decimal(18, 1)
    ) AS minutos
FROM jerarquia_generos AS j
LEFT JOIN dbo.canciones AS c
    ON c.genero_id = j.genero_id
LEFT JOIN dbo.reproducciones AS r
    ON r.cancion_id = c.cancion_id
    AND r.tipo_contenido = N'Canción'
GROUP BY
    j.genero_principal_id,
    j.genero_principal;
GO

SELECT
    genero_principal,
    reproducciones_validas,
    oyentes_distintos,
    minutos
FROM dbo.vw_bi_kpi_genero_principal
ORDER BY reproducciones_validas DESC, genero_principal;
```

![req3](images/requerimiento3.png)

### Requerimiento 4

*Consulta SQL pendiente de documentar.*

![r4](images/requerimiento4.png)

### Requerimiento 5

```sql
CREATE OR ALTER VIEW dbo.vw_usuarios_latam
AS
SELECT
    usuario_id,
    nombre_usuario,
    pais,
    plan_suscripcion,
    fecha_alta
FROM dbo.usuarios
WHERE pais IN (N'AR', N'CL', N'CO', N'MX', N'PE')
WITH CHECK OPTION;
GO

SELECT *
FROM dbo.vw_usuarios_latam
ORDER BY pais, nombre_usuario;
GO
```

### Requerimiento 6

```sql
CREATE OR ALTER VIEW dbo.vw_bi_consumo_pais_plan
WITH SCHEMABINDING
AS
SELECT
    u.pais,
    u.plan_suscripcion,
    COUNT(r.reproduccion_id) AS reproducciones_validas,
    CAST(
        SUM(CAST(r.segundos_escuchados AS bigint)) / 60.0
        AS decimal(18,1)
    ) AS minutos
FROM dbo.usuarios AS u
INNER JOIN dbo.reproducciones AS r
    ON r.usuario_id = u.usuario_id
WHERE r.tipo_contenido = N'Canción'
  AND r.segundos_escuchados >= 30
GROUP BY
    u.pais,
    u.plan_suscripcion;
GO

SELECT
    pais,
    plan_suscripcion,
    reproducciones_validas,
    minutos
FROM dbo.vw_bi_consumo_pais_plan
ORDER BY minutos DESC;
GO
```
SQL Server rechaza el cambio porque la vista enlazada al esquema depende de plan_suscripcion. La columna conserva su definición y el cuadro de mando sigue funcionando con la vista existente.
Para hacer el cambio, hay que coordinar estos pasos:
1. Guardar la definición de la vista y revisar otras dependencias de la columna.
2. Quitar temporalmente SCHEMABINDING mediante ALTER VIEW, conservando la misma consulta.
3. Ampliar la columna, manteniendo su nulabilidad original: NULL o NOT NULL.
4. Volver a ejecutar la definición de la vista con WITH SCHEMABINDING.
5. Comprobar la consulta del cuadro de mando y confirmar los cambios.

### Requerimiento 7

```sql
SELECT
    d.referencing_schema_name AS esquema,
    d.referencing_entity_name AS vista
FROM sys.dm_sql_referencing_entities(
    N'dbo.reproducciones', N'OBJECT'
) AS d
INNER JOIN sys.views AS v
    ON v.object_id = d.referencing_id
WHERE v.name LIKE 'vw[_]bi[_]%'
ORDER BY esquema, vista

```

![r7a](images/requerimiento7a.png)
```sql
SELECT
    d.referencing_schema_name AS esquema,
    d.referencing_entity_name AS vista
FROM sys.dm_sql_referencing_entities(
    N'dbo.vw_bi_hechos_reproduccion', 'OBJECT'
) AS d
INNER JOIN sys.views AS v
    ON v.object_id = d.referencing_id
ORDER BY esquema, vista
```

![r7b](images/requerimiento7b.png)
