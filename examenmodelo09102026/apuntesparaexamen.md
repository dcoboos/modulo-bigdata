# Apuntes SQL — índice de ejercicios y ejemplos resueltos

Ejemplos completos de tus ejercicios de CierzoDB y SonoraDB para consultar sin conexión. Busca en el índice la técnica que necesitas y ve al ejercicio correspondiente. Ejecuta cada ejemplo en su base de datos.

## Índice por ejercicio

- [Cierzo 1 — Ventas internacionales: JOIN y fechas](#cierzo-1)
- [Cierzo 2 — Facturas superiores al doble de la media: subconsulta](#cierzo-2)
- [Cierzo 3 — Cobros de clientes de comerciales: IN anidados](#cierzo-3)
- [Cierzo 4 — Cobro parcial: CTE y suma por factura](#cierzo-4)
- [Cierzo 5 — Facturación por país y segmento: CTE encadenadas](#cierzo-5)
- [Cierzo 6 — Jerarquía de unidades: CTE recursiva y ruta](#cierzo-6)
- [Cierzo 7 — Cuenta de resultados: vista y UNION ALL](#cierzo-7)
- [Cierzo 8 — Presupuesto frente a gasto: vista y LEFT JOIN](#cierzo-8)
- [Cierzo 9 — Riesgo de clientes: dos CTE y saldo vencido](#cierzo-9)
- [Cierzo 10 — Copia de facturas del T3: SELECT INTO](#cierzo-10)
- [Cierzo 11 — Facturas enriquecidas: SELECT INTO y CASE](#cierzo-11)
- [Cierzo 12 — Cobros del T3: temporal y TOP 3](#cierzo-12)
- [Cierzo 13 — Depuración de staging: DISTINCT y tablas temporales](#cierzo-13)
- [Cierzo 14 — Subordinados del CFO: recursión](#cierzo-14)
- [Cierzo 15 — Foto del cierre: tabla permanente](#cierzo-15)
- [Sonora ejemplo 10 — CTE encadenadas frente a subconsultas](#sonora-ejemplo-10)
- [Sonora ejemplo 11 — Árbol de géneros: CTE recursiva](#sonora-ejemplo-11)
- [Sonora ejercicio 1 — Canciones por encima del máximo de Luna Roja](#sonora-1)
- [Sonora ejercicio 2 — Canciones reproducidas en Smart TV: IN](#sonora-2)
- [Sonora ejercicio 3 — Artistas sin canciones: NOT EXISTS](#sonora-3)
- [Sonora ejercicio 4 — Usuarios con reproducciones sin canción: EXISTS](#sonora-4)
- [Sonora ejercicio 5 — Usuarios con al menos cuatro reproducciones válidas](#sonora-5)
- [Sonora ejercicio 6 — Recuento correlacionado por canción](#sonora-6)
- [Sonora ejercicio 7 — Canciones nunca escuchadas por usuarios Free](#sonora-7)
- [Sonora ejercicio 8 — Staging: detectar e insertar usuarios nuevos](#sonora-8)
- [Sonora ejercicio 9 — Consumo por país y plan: CTE encadenadas](#sonora-9)
- [Sonora ejercicio 10 — Organigrama completo con ruta](#sonora-10)
- [Sonora ejercicio 11 — Urbano y todos sus subgéneros](#sonora-11)
- [Sonora ejercicio 12 — Subordinados de Tomás Vidal](#sonora-12)

---

<a id="cierzo-1"></a>

## Cierzo 1 — Ventas internacionales: JOIN y fechas

**Qué hace y en qué fijarte:** Filtra el país del cliente, no el de la unidad. El rango literal se conserva del original; si se exige obtener el trimestre de periodos, usa el JOIN por fechas.

```sql
SELECT
    f.factura_id,
    f.fecha_emision,
    cl.razon_social,
    cl.pais,
    u.nombre AS unidad,
    c.nombre AS cuenta,
    f.importe
FROM dbo.facturas AS f
INNER JOIN dbo.clientes AS cl
    ON cl.cliente_id = f.cliente_id
INNER JOIN dbo.unidades AS u
    ON u.unidad_id = f.unidad_id
INNER JOIN dbo.cuentas AS c
    ON c.cuenta_id = f.cuenta_id
WHERE f.importe >= 80000
    AND f.fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
    AND cl.pais <> 'ES'
ORDER BY f.importe DESC;
```

<a id="cierzo-2"></a>

## Cierzo 2 — Facturas superiores al doble de la media: subconsulta

**Qué hace y en qué fijarte:** La media es global, calculada sobre todas las facturas.

```sql
SELECT 
f.factura_id,c.razon_social,f.fecha_emision,f.importe
FROM (
SELECT cliente_id,factura_id,fecha_emision,importe,(SELECT AVG(importe) from dbo.facturas) AS media

FROM facturas
) as f

INNER JOIN dbo.clientes as c
ON c.cliente_id=f.cliente_id

where importe>2*media 
ORDER BY importe DESC
```

<a id="cierzo-3"></a>

## Cierzo 3 — Cobros de clientes de comerciales: IN anidados

**Qué hace y en qué fijarte:** Cada IN devuelve una columna. Cadena: cobros.factura_id → facturas.cliente_id → clientes.gestor_id → empleados.empleado_id. Corregido: empleados no tiene gestor_id.

```sql
SELECT 
metodo,COUNT(*) as cobros,SUM(importe) AS importe_cobrado
FROM cobros 
where factura_id IN(

SELECT 
factura_id
FROM facturas 
where cliente_id IN (

SELECT cliente_id

FROM clientes 
where gestor_id IN (
SELECT empleado_id
FROM dbo.empleados WHERE puesto = N'Comercial')))
GROUP BY metodo
ORDER BY importe_cobrado DESC
```

<a id="cierzo-4"></a>

## Cierzo 4 — Cobro parcial: CTE y suma por factura

**Qué hace y en qué fijarte:** Agrupa los cobros antes del JOIN para evitar duplicar facturas. Parcial: cobrado > 0 y cobrado < importe.

```sql
WITH cobros_por_factura AS (
    SELECT
        factura_id,
        SUM(importe) AS cobrado
    FROM dbo.cobros
    GROUP BY factura_id
)
SELECT
    f.factura_id,
    cl.razon_social,
    f.importe,
    cpf.cobrado,
    f.importe - cpf.cobrado AS pendiente
FROM dbo.facturas AS f
INNER JOIN cobros_por_factura AS cpf
    ON cpf.factura_id = f.factura_id
INNER JOIN dbo.clientes AS cl
    ON cl.cliente_id = f.cliente_id
WHERE cpf.cobrado > 0
    AND cpf.cobrado < f.importe
ORDER BY pendiente DESC, f.factura_id ASC;
```

<a id="cierzo-5"></a>

## Cierzo 5 — Facturación por país y segmento: CTE encadenadas

**Qué hace y en qué fijarte:** Filtrar → enriquecer → agrupar. El filtro del total puede ir en la consulta exterior.

```sql
WITH facturas_t3 AS (
SELECT 
importe,factura_id,cliente_id
FROM facturas where 
fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'


),
enriquecidas AS(
SELECT pais,segmento,f.importe
FROM clientes as c
INNER JOIN facturas_t3 as f
ON f.cliente_id=c.cliente_id

),
por_segmento AS(
SELECT 
COUNT(*) as facturas,
pais,segmento,SUM(importe) as importe
FROM enriquecidas
GROUP BY pais,segmento

)

SELECT pais,segmento,facturas,importe FROM por_segmento
where importe>200000 
ORDER BY importe DESC
```

<a id="cierzo-6"></a>

## Cierzo 6 — Jerarquía de unidades: CTE recursiva y ruta

**Qué hace y en qué fijarte:** El hijo apunta al identificador del padre. Añade j.ruta, no j.nombre. Ambos CAST deben coincidir.

```sql
WITH jerarquia AS(

SELECT 
unidad_id,nombre,tipo,0 as nivel,CAST(nombre AS nvarchar(max)) as ruta

FROM unidades
where unidad_padre_id is null
UNION ALL

SELECT 
u2.unidad_id,u2.nombre,u2.tipo,j.nivel+1,CAST(j.ruta + N' > ' + u2.nombre AS nvarchar(max)) as ruta
FROM unidades as u2
INNER JOIN jerarquia as j
ON u2.unidad_padre_id = j.unidad_id
)

SELECT unidad_id,nombre,tipo,nivel,ruta FROM jerarquia
ORDER BY ruta
```

<a id="cierzo-7"></a>

## Cierzo 7 — Cuenta de resultados: vista y UNION ALL

**Qué hace y en qué fijarte:** Una fila por ejercicio, trimestre y cuenta. UNION ALL combina ingresos y gastos sin eliminar filas.

```sql
CREATE OR ALTER VIEW dbo.vw_cuenta_resultados
AS
SELECT
    p.ejercicio,
    p.trimestre,
    c.tipo,
    c.nombre AS cuenta,
    SUM(f.importe) AS importe
FROM dbo.facturas AS f
INNER JOIN dbo.periodos AS p
    ON f.fecha_emision BETWEEN p.fecha_inicio AND p.fecha_fin
INNER JOIN dbo.cuentas AS c
    ON c.cuenta_id = f.cuenta_id
GROUP BY
    p.ejercicio, p.trimestre, c.cuenta_id, c.tipo, c.nombre

UNION ALL

SELECT
    p.ejercicio,
    p.trimestre,
    c.tipo,
    c.nombre AS cuenta,
    SUM(g.importe) AS importe
FROM dbo.gastos AS g
INNER JOIN dbo.periodos AS p
    ON g.fecha BETWEEN p.fecha_inicio AND p.fecha_fin
INNER JOIN dbo.cuentas AS c
    ON c.cuenta_id = g.cuenta_id
GROUP BY
    p.ejercicio, p.trimestre, c.cuenta_id, c.tipo, c.nombre;
GO

SELECT
    trimestre,
    tipo,
    SUM(importe) AS importe
FROM dbo.vw_cuenta_resultados
WHERE ejercicio = 2026
GROUP BY trimestre, tipo
ORDER BY trimestre, tipo;
```

<a id="cierzo-8"></a>

## Cierzo 8 — Presupuesto frente a gasto: vista y LEFT JOIN

**Qué hace y en qué fijarte:** Parte del presupuesto. Une el gasto por periodo, unidad y cuenta; COALESCE convierte la ausencia en 0.

```sql
CREATE OR ALTER VIEW dbo.vw_presupuesto_gastos
AS
WITH gasto_real AS (
    SELECT
        p.periodo_id,
        g.unidad_id,
        g.cuenta_id,
        SUM(g.importe) AS gasto_real
    FROM dbo.gastos AS g
    INNER JOIN dbo.periodos AS p
        ON g.fecha BETWEEN p.fecha_inicio AND p.fecha_fin
    GROUP BY
        p.periodo_id,
        g.unidad_id,
        g.cuenta_id
)
SELECT
    p.ejercicio,
    p.trimestre,
    u.nombre AS unidad,
    c.nombre AS cuenta,
    pr.importe AS presupuesto,
    COALESCE(gr.gasto_real, 0) AS gasto_real,
    COALESCE(gr.gasto_real, 0) - pr.importe AS desviacion
FROM dbo.presupuestos AS pr
INNER JOIN dbo.periodos AS p
    ON p.periodo_id = pr.periodo_id
INNER JOIN dbo.unidades AS u
    ON u.unidad_id = pr.unidad_id
INNER JOIN dbo.cuentas AS c
    ON c.cuenta_id = pr.cuenta_id
LEFT JOIN gasto_real AS gr
    ON gr.periodo_id = pr.periodo_id
    AND gr.unidad_id = pr.unidad_id
    AND gr.cuenta_id = pr.cuenta_id
WHERE c.tipo = 'Gasto';
GO

SELECT
    unidad,
    cuenta,
    presupuesto,
    gasto_real,
    desviacion
FROM dbo.vw_presupuesto_gastos
WHERE ejercicio = 2026
    AND trimestre = 3
    AND desviacion > 5000
ORDER BY desviacion DESC;
```

<a id="cierzo-9"></a>

## Cierzo 9 — Riesgo de clientes: dos CTE y saldo vencido

**Qué hace y en qué fijarte:** Exposición = importe − cobrado. Vencida: saldo positivo y vencimiento < fecha de corte.

```sql
CREATE OR ALTER VIEW dbo.vw_riesgo_cliente
AS
WITH cobros_por_factura AS (
    SELECT
        factura_id,
        SUM(importe) AS cobrado
    FROM dbo.cobros
    GROUP BY factura_id
),
saldos_por_factura AS (
    SELECT
        f.factura_id,
        f.cliente_id,
        f.fecha_vencimiento,
        f.importe - COALESCE(c.cobrado, 0) AS pendiente
    FROM dbo.facturas AS f
    LEFT JOIN cobros_por_factura AS c
        ON c.factura_id = f.factura_id
)
SELECT
    cl.cliente_id,
    cl.razon_social,
    cl.rating,
    cl.limite_credito,
    COALESCE(SUM(s.pendiente), 0) AS exposicion,
    SUM(
        CASE
            WHEN s.fecha_vencimiento < '2026-09-30'
                AND s.pendiente > 0
            THEN s.pendiente
            ELSE 0
        END
    ) AS saldo_vencido
FROM dbo.clientes AS cl
LEFT JOIN saldos_por_factura AS s
    ON s.cliente_id = cl.cliente_id
GROUP BY
    cl.cliente_id,
    cl.razon_social,
    cl.rating,
    cl.limite_credito;
GO

SELECT
    cliente_id,
    razon_social,
    rating,
    limite_credito,
    exposicion,
    saldo_vencido
FROM dbo.vw_riesgo_cliente
WHERE exposicion > limite_credito
ORDER BY exposicion DESC;
```

<a id="cierzo-10"></a>

## Cierzo 10 — Copia de facturas del T3: SELECT INTO

**Qué hace y en qué fijarte:** SELECT INTO crea y carga. DROP permite repetir la creación de esta copia.

```sql
DROP TABLE IF EXISTS dbo.facturas_2026_t3;

SELECT
    factura_id,
    cliente_id,
    fecha_emision,
    fecha_vencimiento,
    importe
INTO dbo.facturas_2026_t3
FROM dbo.facturas
WHERE fecha_emision BETWEEN '2026-07-01' AND '2026-09-30';


SELECT
    COUNT(*) AS facturas,
    SUM(importe) AS importe_total,
    MIN(fecha_emision) AS primera_emision,
    MAX(fecha_emision) AS ultima_emision
FROM dbo.facturas_2026_t3;
```

<a id="cierzo-11"></a>

## Cierzo 11 — Facturas enriquecidas: SELECT INTO y CASE

**Qué hace y en qué fijarte:** CASE distingue sin cobro, parcial y cobrada. LEFT JOIN conserva facturas sin pagos.

```sql
DROP TABLE IF EXISTS dbo.facturas_enriquecidas;
WITH cobros_por_factura AS(
SELECT factura_id,SUM(importe) as cobrado
FROM cobros 
GROUP BY factura_id
)
SELECT 
f.factura_id,c.razon_social,c.pais,f.fecha_emision,f.importe,COALESCE(co.cobrado,0) as cobrado,f.importe-COALESCE(co.cobrado,0) as pendiente,
CASE WHEN COALESCE(co.cobrado,0)=0 THEN 'Sin cobro'
WHEN f.importe-co.cobrado>0 THEN N'Cobro parcial'
ELSE 'Cobrada'
END AS estado_cobro
INTO dbo.facturas_enriquecidas
FROM facturas as f
INNER JOIN clientes as c
ON c.cliente_id=f.cliente_id
LEFT JOIN cobros_por_factura as co
ON co.factura_id=f.factura_id


SELECT 
estado_cobro,COUNT(*) AS facturas,SUM(importe) AS importe,SUM(pendiente) AS pendiente
FROM facturas_enriquecidas
GROUP BY estado_cobro
ORDER BY facturas DESC	
```

<a id="cierzo-12"></a>

## Cierzo 12 — Cobros del T3: temporal y TOP 3

**Qué hace y en qué fijarte:** La temporal permite dos consultas sobre el mismo cruce. Filtra por fecha_cobro.

```sql
DROP TABLE IF EXISTS #cobros_t3;

SELECT 
co.cobro_id,co.fecha_cobro,co.importe,co.metodo,c.razon_social
INTO #cobros_t3
FROM cobros as co
INNER JOIN facturas as f
ON f.factura_id=co.factura_id
INNER JOIN clientes as c
ON c.cliente_id=f.cliente_id

where fecha_cobro BETWEEN '2026-07-01' and '2026-09-30'

--APARTADO A
SELECT metodo,COUNT(*) as cobros,SUM(importe) as importe_cobrado
FROM #cobros_t3
GROUP BY metodo
ORDER BY importe_cobrado DESC
-- APARTADO B
SELECT TOP (3)
    razon_social,
    SUM(importe) AS importe_cobrado
FROM #cobros_t3
GROUP BY razon_social
ORDER BY importe_cobrado DESC;
```

<a id="cierzo-13"></a>

## Cierzo 13 — Depuración de staging: DISTINCT y tablas temporales

**Qué hace y en qué fijarte:** DISTINCT elimina filas idénticas completas. NOT IN funciona aquí porque cobros.cobro_id es NOT NULL; para conjuntos con NULL considera NOT EXISTS.

```sql
DROP TABLE IF EXISTS #lote_valido;
DROP TABLE IF EXISTS #lote_unico;

SELECT DISTINCT 
*
INTO #lote_unico 
FROM stg_cobros

SELECT 
*
INTO #lote_valido
FROM #lote_unico
where  cobro_id NOT IN(
SELECT cobro_id FROM cobros) 
AND factura_id IN(SELECT factura_id from facturas)
and importe>0
--APARTADO A
SELECT
    'stg_cobros' AS etapa,
    COUNT(*) AS filas
FROM dbo.stg_cobros

UNION ALL

SELECT
    '#lote_unico' AS etapa,
    COUNT(*) AS filas
FROM #lote_unico

UNION ALL

SELECT
    '#lote_valido' AS etapa,
    COUNT(*) AS filas
FROM #lote_valido

ORDER BY filas DESC;
--APARTADO B
SELECT * FROM #lote_valido
order by cobro_id
```

<a id="cierzo-14"></a>

## Cierzo 14 — Subordinados del CFO: recursión

**Qué hace y en qué fijarte:** La CTE recursiva admite nuevos niveles. nivel > 0 excluye al CFO. MAXRECURSION 0 presupone una jerarquía sin ciclos.

```sql
WITH jerarquia AS(

SELECT 
empleado_id,nombre,puesto,0 as nivel
FROM empleados 
where nombre='Álvaro Montes'
UNION ALL

SELECT 
e.empleado_id,e.nombre,e.puesto,j.nivel + 1
FROM empleados as e
INNER JOIN jerarquia as j
ON j.empleado_id=e.jefe_id
)

SELECT nombre,puesto,nivel
FROM jerarquia
where nivel>0
ORDER BY nivel, nombre
OPTION (MAXRECURSION 0);
 /*
 Elijo una CTE recursiva, porque recorre los niveles de mando hasta que no encuentra más subordinados. 
 Las subconsultas anidadas fijan un número de niveles: habría que modificar la consulta si la jerarquía creciera más allá de ellos.
 */
```

<a id="cierzo-15"></a>

## Cierzo 15 — Foto del cierre: tabla permanente

**Qué hace y en qué fijarte:** Hasta el cierre incluye T1, T2 y T3. No borres ni regeneres la foto cuando quieras conservar el cierre original.

```sql
SELECT
    cl.cliente_id,
    cl.razon_social,
    COALESCE(SUM(co.importe), 0) AS importe_cobrado,
    CAST('2026-09-30' AS date) AS fecha_foto
INTO dbo.cierre_cobros_2026_t3
FROM dbo.clientes AS cl
LEFT JOIN dbo.facturas AS f
    ON f.cliente_id = cl.cliente_id
LEFT JOIN dbo.cobros AS co
    ON co.factura_id = f.factura_id
    AND co.fecha_cobro <= '2026-09-30'
GROUP BY
    cl.cliente_id,
    cl.razon_social;


    SELECT
    cliente_id,
    razon_social,
    importe_cobrado,
    fecha_foto
FROM dbo.cierre_cobros_2026_t3
ORDER BY importe_cobrado DESC;
```

<a id="sonora-ejemplo-10"></a>

## Sonora ejemplo 10 — CTE encadenadas frente a subconsultas

**Qué hace y en qué fijarte:** Calcula reproducciones y minutos por género en tres pasos: filtrar, añadir género y agregar. Incluye el mismo proceso mediante CTE encadenadas y mediante subconsultas anidadas en FROM.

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
Referencia a la captura original (no incluida): `images/ejemplo10ctes.png`.

<a id="sonora-ejemplo-11"></a>

## Sonora ejemplo 11 — Árbol de géneros: CTE recursiva

**Qué hace y en qué fijarte:** Recorre el árbol de géneros desde las raíces y devuelve nivel y ruta. Es una CTE recursiva: se consulta a sí misma para encontrar hijos a cualquier profundidad.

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

<a id="sonora-1"></a>

## Sonora ejercicio 1 — Canciones por encima del máximo de Luna Roja

**Qué hace y en qué fijarte:** Busca canciones cuya duración supera la duración máxima de las canciones de Luna Roja. Ejemplo de subconsulta escalar: MAX devuelve un único valor con el que compara cada canción.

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
Referencia a la captura original (no incluida): `images/ejercicio1.png`.

<a id="sonora-2"></a>

## Sonora ejercicio 2 — Canciones reproducidas en Smart TV: IN

**Qué hace y en qué fijarte:** Busca las canciones que aparecen en reproducciones realizadas desde Smart TV. Ejemplo de IN: la subconsulta devuelve una lista de identificadores.

```sql
SELECT titulo 
FROM canciones as c
where c.cancion_id IN( 
SELECT r.cancion_id  FROM dbo.reproducciones AS r where dispositivo = 'Smart TV' 
)
ORDER BY titulo ASC
```
Referencia a la captura original (no incluida): `images/ejercicio2.png`.

<a id="sonora-3"></a>

## Sonora ejercicio 3 — Artistas sin canciones: NOT EXISTS

**Qué hace y en qué fijarte:** Devuelve artistas sin ninguna canción. Ejemplo de NOT EXISTS correlacionado: se comprueba para cada artista si existe una canción con su identificador.

```sql
SELECT a.nombre 
FROM artistas as a
where NOT EXISTS (
SELECT c.artista_id FROM dbo.canciones as c
where c.artista_id=a.artista_id)
```
Referencia a la captura original (no incluida): `images/ejercicio3.png`.

<a id="sonora-4"></a>

## Sonora ejercicio 4 — Usuarios con reproducciones sin canción: EXISTS

**Qué hace y en qué fijarte:** Devuelve usuarios que tienen alguna reproducción sin canción asociada. Ejemplo de EXISTS correlacionado e IS NULL.

```sql
SELECT u.nombre_usuario,u.plan_suscripcion
FROM usuarios AS u
where EXISTS
(SELECT r.cancion_id FROM dbo.reproducciones AS r
where r.usuario_id=u.usuario_id and r.cancion_id is NULL)
ORDER BY u.nombre_usuario

```
Referencia a la captura original (no incluida): `images/ejercicio4.png`.

<a id="sonora-5"></a>

## Sonora ejercicio 5 — Usuarios con al menos cuatro reproducciones válidas

**Qué hace y en qué fijarte:** Cuenta las reproducciones válidas por usuario y selecciona quienes tienen al menos cuatro. Incluye dos formas de resolverlo: subconsulta en FROM y CTE. En este ejercicio se utiliza > 30 segundos.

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
Referencia a la captura original (no incluida): `images/ejercicio5.png`.

<a id="sonora-6"></a>

## Sonora ejercicio 6 — Recuento correlacionado por canción

**Qué hace y en qué fijarte:** Muestra canciones de Nébula o DJ Coral y calcula su número de reproducciones con una subconsulta correlacionada en SELECT. La subconsulta se relaciona con la canción exterior mediante cancion_id.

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
Referencia a la captura original (no incluida): `images/ejercicio6.png`.

<a id="sonora-7"></a>

## Sonora ejercicio 7 — Canciones nunca escuchadas por usuarios Free

**Qué hace y en qué fijarte:** Busca canciones para las que no existe ninguna reproducción de un usuario Free. Ejemplo de NOT EXISTS con un JOIN dentro de la subconsulta.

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
Referencia a la captura original (no incluida): `images/ejercicio7.png`.

<a id="sonora-8"></a>

## Sonora ejercicio 8 — Staging: detectar e insertar usuarios nuevos

**Qué hace y en qué fijarte:** Detecta usuarios de staging que no están en usuarios y muestra cómo insertarlos. Ejemplo de INSERT SELECT con NOT EXISTS. El SELECT * del original presupone que las columnas de staging coinciden, en número y orden, con la lista del INSERT.

```sql
SELECT * FROM stg_usuarios as stgu where NOT EXISTS
(SELECT u.usuario_id FROM dbo.usuarios as u
WHERE stgu.usuario_id=u.usuario_id)



INSERT INTO usuarios(usuario_id,nombre_usuario,email,pais,plan_suscripcion,fecha_alta)
SELECT * FROM stg_usuarios as stgu where NOT EXISTS
(SELECT u.usuario_id FROM dbo.usuarios as u
WHERE stgu.usuario_id=u.usuario_id)
```
Referencia a la captura original (no incluida): `images/ejericio8.png`.

<a id="sonora-9"></a>

## Sonora ejercicio 9 — Consumo por país y plan: CTE encadenadas

**Qué hace y en qué fijarte:** Filtra reproducciones válidas, añade el país y el plan de cada usuario y calcula totales por grupo. Ejemplo de tres CTE encadenadas: limpiar, enriquecer y agregar. Aquí se utiliza >= 30 segundos.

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
Referencia a la captura original (no incluida): `images/ejercicio9.png`.

<a id="sonora-10"></a>

## Sonora ejercicio 10 — Organigrama completo con ruta

**Qué hace y en qué fijarte:** Recorre el organigrama desde los empleados sin jefe y construye nivel y ruta completa. Ejemplo de CTE recursiva: jefe_id del hijo coincide con empleado_id del padre; la ruta se amplía a partir de o.ruta.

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
Referencia a la captura original (no incluida): `images/ejercicio10.png`.

<a id="sonora-11"></a>

## Sonora ejercicio 11 — Urbano y todos sus subgéneros

**Qué hace y en qué fijarte:** Parte del género Urbano y recorre todos sus subgéneros, después muestra sus canciones y artistas. Ejemplo de CTE recursiva que empieza en un nodo concreto, no necesariamente en la raíz.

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
Referencia a la captura original (no incluida): `images/ejercicio11.png`.

<a id="sonora-12"></a>

## Sonora ejercicio 12 — Subordinados de Tomás Vidal

**Qué hace y en qué fijarte:** Parte de Tomás Vidal y busca sus subordinados directos e indirectos. Ejemplo de CTE recursiva con nivel relativo: nivel > 0 excluye al empleado inicial.

```sql
WITH organigrama as (
SELECT empleado_id,nombre,puesto,0 as nivel

FROM empleados 
where nombre='Tomás Vidal'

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
Referencia a la captura original (no incluida): `images/ejercicio12.png`.

