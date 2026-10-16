# Modelo de datos

**Propósito:** representar el esquema en estrella utilizado para analizar ventas por cliente y producto.

Los tres objetos son **vistas** del esquema `gold`. Las marcas `PK` y `FK` del diagrama indican su función lógica en el modelo; no representan restricciones físicas creadas por el DDL.

```mermaid
erDiagram
    dim_customers o|--o{ fact_sales : customer_key
    dim_products o|--o{ fact_sales : product_key

    dim_customers {
        bigint customer_key PK
        int customer_id
        nvarchar(50) customer_number
        nvarchar(50) first_name
        nvarchar(50) last_name
        nvarchar(50) country
        nvarchar(50) marital_status
        nvarchar(50) gender
        date birthdate
        date create_date
    }
    dim_products {
        bigint product_key PK
        int product_id
        nvarchar(50) product_number
        nvarchar(50) product_name
        nvarchar(50) category_id
        nvarchar(50) category
        nvarchar(50) subcategory
        nvarchar(50) maintenance
        int cost
        nvarchar(50) product_line
        date start_date
    }
    fact_sales {
        nvarchar(50) order_number
        bigint product_key FK
        bigint customer_key FK
        date order_date
        date shipping_date
        date due_date
        int sales_amount
        int quantity
        int price
    }
```

## Granularidad y claves

| Objeto | Granularidad prevista | Claves y relaciones |
|---|---|---|
| `gold.dim_customers` | Un registro por cliente CRM, si las uniones ERP no multiplican filas. | `customer_key` calculada ordenando por `cst_id`; `customer_id` identifica al cliente CRM y `customer_number` integra ERP. |
| `gold.dim_products` | Un registro por código de producto vigente, si las fuentes cumplen la unicidad esperada. | `product_key` calculada ordenando por `prd_start_dt, prd_key`; `product_number` permite relacionar ventas. |
| `gold.fact_sales` | Una fila por línea de venta Silver, si las uniones con dimensiones tienen una sola coincidencia. | `customer_key` y `product_key` referencian lógicamente las dimensiones. No se declara una clave única de línea de venta. |

Un pedido puede tener varias líneas: `order_number` no identifica por sí solo una fila. El SQL tampoco garantiza la unicidad de la combinación pedido/producto.

La cardinalidad del diagrama admite una dimensión ausente porque los `LEFT JOIN` pueden producir claves nulas en ventas; el objetivo de calidad es que cada línea encuentre ambas dimensiones.

## Medidas y fechas

| Campo | Uso analítico | Consideración |
|---|---|---|
| `sales_amount` | Importe de ventas por cliente, producto o periodo. | Se puede sumar por líneas sin duplicarlas; moneda e impuestos no están especificados en el SQL. |
| `quantity` | Unidades vendidas. | Se puede sumar por líneas. |
| `price` | Precio unitario de la línea. | No se debe sumar como indicador de ventas. |
| `cost` | Coste del producto vigente. | Es un atributo de la dimensión, no un coste histórico de cada venta. |
| `order_date` | Fecha de pedido. | Referencia temporal para analizar ventas. |
| `shipping_date` | Fecha de envío. | Permite comparar pedido y envío. |
| `due_date` | Fecha de vencimiento o compromiso según el origen. | El SQL no precisa su significado operativo. |

No existe una dimensión de fechas en el DDL actual; las tres fechas están directamente en la vista de hechos.

## Comportamiento de las claves

`ROW_NUMBER()` devuelve claves `BIGINT` calculadas en cada consulta. No se almacenan y pueden variar si cambian los datos. Si hay empates en las columnas de ordenación, el SQL no define un desempate adicional.

Las relaciones son lógicas: los controles de [calidad Gold](../tests/quality_checks_gold.sql) buscan duplicados de claves calculadas y ventas sin correspondencia; no crean restricciones `PRIMARY KEY` ni `FOREIGN KEY`.

El detalle de cada atributo está en el [catálogo de datos](data_catalog.md).

Fuente: [vistas Gold](../scripts/gold/ddl_gold.sql) y [tipos Silver](../scripts/silver/ddl_silver.sql).
