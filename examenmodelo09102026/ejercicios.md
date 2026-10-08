## EJERCICIO 1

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
```

## EJERCICIO 2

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

## EJERCICIO 3

```sql
SELECT 
metodo,COUNT(*) as cobros,SUM(importe) as importe
FROM cobros 
where factura_id IN(

SELECT 
factura_id
FROM facturas 
where cliente_id IN (

SELECT cliente_id

FROM clientes 
where gestor_id IN (
SELECT gestor_id 
FROM empleados where gestor_id IN (SELECT empleado_id FROM empleados where puesto='Comercial'))))
GROUP BY metodo
ORDER BY importe DESC
```

## EJERCICIO 4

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

## EJERCICIO 5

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

## EJERCICIO 6

``` sql
WITH jerarquia AS(

SELECT 
unidad_id,nombre,tipo,0 as nivel,CAST(nombre AS varchar(100)) as ruta

FROM unidades
where unidad_padre_id is null
UNION ALL

SELECT 
u2.unidad_id,u2.nombre,u2.tipo,j.nivel+1,CAST(j.ruta + '>' + u2.nombre as varchar(100)) as ruta
FROM unidades as u2
INNER JOIN jerarquia as j
ON u2.unidad_padre_id = j.unidad_id
)

SELECT unidad_id,nombre,tipo,nivel,ruta FROM jerarquia
ORDER BY ruta
```

## EJERCICIO 7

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

## EJERCICIO 9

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

## EJERCICIO 10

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

## EJERCICIO 11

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
WHEN f.importe-co.cobrado>0 THEN 'Cobro Parcial'
ELSE 'Cobrada'
END AS estado_cobro
INTO dbo.facturas_enriquecidas
FROM facturas as f
INNER JOIN clientes as c
ON c.cliente_id=f.cliente_id
LEFT JOIN cobros_por_factura as co
ON co.factura_id=f.factura_id


SELECT 
estado_cobro,COUNT(*) AS facturas,SUM(importe),SUM(pendiente)
FROM facturas_enriquecidas
GROUP BY estado_cobro
ORDER BY facturas DESC	
```

## EJERCICIO 12

```sql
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

## EJERCICIO 13

```sql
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

## EJERCICIO 14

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
GROUP BY nivel,nombre,puesto
 /*
 Elijo una CTE recursiva, porque recorre los niveles de mando hasta que no encuentra más subordinados. 
 Las subconsultas anidadas fijan un número de niveles: habría que modificar la consulta si la jerarquía creciera más allá de ellos.
 */
```

## EJERCICIO 15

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
