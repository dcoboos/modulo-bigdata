# Catálogo de datos — Capa Gold

Los tipos de dato corresponden a las definiciones SQL de `scripts/gold/ddl_gold.sql` y `scripts/silver/ddl_silver.sql`. Los ejemplos son ilustrativos.

## `gold.dim_customers`

**Propósito:** reunir la información comercial, demográfica y geográfica de los clientes del CRM, complementándola con datos del ERP.

| Columna | Tipo de dato | Descripción de negocio | Ejemplo | Origen Silver |
|---|---|---|---|---|
| `customer_key` | `BIGINT` | Clave técnica calculada para relacionar el cliente con sus ventas. | `1` | Calculada con `ROW_NUMBER()`, ordenado por `silver.crm_cust_info.cst_id`, tras las uniones. |
| `customer_id` | `INT` | Identificador del cliente en el CRM. | `11000` | `silver.crm_cust_info.cst_id` |
| `customer_number` | `NVARCHAR(50)` | Código de cliente utilizado para integrar CRM y ERP. | `AW00011000` | `silver.crm_cust_info.cst_key` |
| `first_name` | `NVARCHAR(50)` | Nombre del cliente. | `Jon` | `silver.crm_cust_info.cst_firstname` |
| `last_name` | `NVARCHAR(50)` | Apellido del cliente. | `Yang` | `silver.crm_cust_info.cst_lastname` |
| `country` | `NVARCHAR(50)` | País de residencia del cliente. | `Australia` | `silver.erp_loc_a101.cntry` |
| `marital_status` | `NVARCHAR(50)` | Estado civil del cliente. | `Married` | `silver.crm_cust_info.cst_marital_status` |
| `gender` | `NVARCHAR(50)` | Género del CRM; si es `n/a` o nulo, utiliza el del ERP y, si este es nulo, devuelve `n/a`. | `Male` | `silver.crm_cust_info.cst_gndr` y `silver.erp_cust_az12.gen` |
| `birthdate` | `DATE` | Fecha de nacimiento del cliente. | `1966-04-08` | `silver.erp_cust_az12.bdate` |
| `create_date` | `DATE` | Fecha de alta del cliente en el CRM. | `2011-01-19` | `silver.crm_cust_info.cst_create_date` |

## `gold.dim_products`

**Propósito:** ofrecer el catálogo de productos vigentes con su clasificación, coste y datos de mantenimiento.

Solo incluye registros de `silver.crm_prd_info` cuyo `prd_end_dt` es nulo.

| Columna | Tipo de dato | Descripción de negocio | Ejemplo | Origen Silver |
|---|---|---|---|---|
| `product_key` | `BIGINT` | Clave técnica calculada para relacionar el producto con las ventas. | `1` | Calculada con `ROW_NUMBER()`, ordenado por `silver.crm_prd_info.prd_start_dt` y `prd_key`, tras la unión. |
| `product_id` | `INT` | Identificador del registro de producto en el CRM. | `212` | `silver.crm_prd_info.prd_id` |
| `product_number` | `NVARCHAR(50)` | Código de producto utilizado para asociarlo con las líneas de venta. | `FR-R92B-58` | `silver.crm_prd_info.prd_key` |
| `product_name` | `NVARCHAR(50)` | Nombre comercial del producto. | `HL Road Frame - Black- 58` | `silver.crm_prd_info.prd_nm` |
| `category_id` | `NVARCHAR(50)` | Código de categoría utilizado para integrar la clasificación del ERP. | `CO_RF` | `silver.crm_prd_info.cat_id` |
| `category` | `NVARCHAR(50)` | Categoría general del producto. | `Components` | `silver.erp_px_cat_g1v2.cat` |
| `subcategory` | `NVARCHAR(50)` | Clasificación más específica del producto. | `Road Frames` | `silver.erp_px_cat_g1v2.subcat` |
| `maintenance` | `NVARCHAR(50)` | Indicador de si el producto requiere mantenimiento según el ERP. | `Yes` | `silver.erp_px_cat_g1v2.maintenance` |
| `cost` | `INT` | Coste del producto registrado en el CRM; el SQL no especifica la moneda. | `868` | `silver.crm_prd_info.prd_cost` |
| `product_line` | `NVARCHAR(50)` | Línea comercial a la que pertenece el producto. | `Road` | `silver.crm_prd_info.prd_line` |
| `start_date` | `DATE` | Fecha de inicio de vigencia del registro de producto. | `2011-07-01` | `silver.crm_prd_info.prd_start_dt` |

## `gold.fact_sales`

**Propósito:** presentar las líneas de venta con sus importes, cantidades y fechas, vinculándolas con las dimensiones de cliente y producto.

La granularidad prevista es una fila por línea de venta de `silver.crm_sales_details`; un pedido puede tener varias líneas.

| Columna | Tipo de dato | Descripción de negocio | Ejemplo | Origen Silver |
|---|---|---|---|---|
| `order_number` | `NVARCHAR(50)` | Número del pedido al que pertenece la línea de venta. | `SO43697` | `silver.crm_sales_details.sls_ord_num` |
| `product_key` | `BIGINT` | Clave del producto asociado a la venta en `gold.dim_products`. | `1` | `silver.crm_sales_details.sls_prd_key` permite buscar `gold.dim_products.product_number`; la clave se calcula a partir de `silver.crm_prd_info`. |
| `customer_key` | `BIGINT` | Clave del cliente asociado a la venta en `gold.dim_customers`. | `1` | `silver.crm_sales_details.sls_cust_id` permite buscar `gold.dim_customers.customer_id`; la clave se calcula a partir de `silver.crm_cust_info`. |
| `order_date` | `DATE` | Fecha en que se realizó el pedido. | `2010-12-29` | `silver.crm_sales_details.sls_order_dt` |
| `shipping_date` | `DATE` | Fecha de envío del pedido. | `2011-01-05` | `silver.crm_sales_details.sls_ship_dt` |
| `due_date` | `DATE` | Fecha de vencimiento o compromiso del pedido, según el campo de origen. | `2011-01-10` | `silver.crm_sales_details.sls_due_dt` |
| `sales_amount` | `INT` | Importe de la línea de venta; el SQL no especifica moneda ni tratamiento de impuestos. | `3578` | `silver.crm_sales_details.sls_sales` |
| `quantity` | `INT` | Número de unidades vendidas en la línea. | `1` | `silver.crm_sales_details.sls_quantity` |
| `price` | `INT` | Precio unitario registrado en la línea de venta. | `3578` | `silver.crm_sales_details.sls_price` |

## Consideraciones del modelo

- Las claves calculadas con `ROW_NUMBER()` son `BIGINT` y pueden cambiar cuando cambian los datos; no son identificadores persistidos.
- Los `LEFT JOIN` conservan registros sin correspondencia, dejando nulos los atributos o las claves relacionados.
- La granularidad prevista depende de que las columnas utilizadas en las uniones no tengan duplicados que multipliquen las filas.
