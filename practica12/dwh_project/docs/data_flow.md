# Diagrama de flujo y linaje

**Propósito:** identificar el recorrido de cada fuente y las dependencias que producen los objetos Gold.

Las flechas representan dependencias de datos. La carga CSV → Bronze la realiza `bronze.load_bronze`; Bronze → Silver, `silver.load_silver`; Silver → Gold corresponde a consultas de vistas.

```mermaid
flowchart LR
    subgraph F["Fuentes CSV"]
        FC["source_crm/cust_info.csv"]
        FP["source_crm/prd_info.csv"]
        FS["source_crm/sales_details.csv"]
        FA["source_erp/CUST_AZ12.csv"]
        FL["source_erp/LOC_A101.csv"]
        FX["source_erp/PX_CAT_G1V2.csv"]
    end
    subgraph B["Bronze · tablas"]
        BC["bronze.crm_cust_info"]
        BP["bronze.crm_prd_info"]
        BS["bronze.crm_sales_details"]
        BA["bronze.erp_cust_az12"]
        BL["bronze.erp_loc_a101"]
        BX["bronze.erp_px_cat_g1v2"]
    end
    subgraph S["Silver · tablas"]
        SC["silver.crm_cust_info"]
        SP["silver.crm_prd_info"]
        SS["silver.crm_sales_details"]
        SA["silver.erp_cust_az12"]
        SL["silver.erp_loc_a101"]
        SX["silver.erp_px_cat_g1v2"]
    end
    subgraph G["Gold · vistas"]
        GC["gold.dim_customers"]
        GP["gold.dim_products"]
        GS["gold.fact_sales"]
    end
    FC --> BC --> SC
    FP --> BP --> SP
    FS --> BS --> SS
    FA --> BA --> SA
    FL --> BL --> SL
    FX --> BX --> SX
    SC --> GC
    SA --> GC
    SL --> GC
    SP -->|"prd_end_dt IS NULL"| GP
    SX --> GP
    SS --> GS
    GC -->|"customer_key"| GS
    GP -->|"product_key"| GS
```

## Transformaciones de Bronze a Silver

| Tabla Silver | Origen Bronze | Transformaciones implementadas |
|---|---|---|
| `silver.crm_cust_info` | `bronze.crm_cust_info` | Excluye identificadores nulos; conserva una fila por `cst_id` priorizando la fecha de alta más reciente; recorta nombres y apellidos; normaliza estado civil y género. |
| `silver.crm_prd_info` | `bronze.crm_prd_info` | Extrae `cat_id` y el código de producto; sustituye costes nulos por cero; traduce la línea comercial; convierte fechas a `DATE`; calcula el fin de vigencia como el día anterior al siguiente inicio mediante `LEAD`. |
| `silver.crm_sales_details` | `bronze.crm_sales_details` | Convierte fechas de enteros a `DATE` y devuelve nulo para cero o longitud distinta de ocho; recalcula ciertos importes inconsistentes; deriva precios nulos o no positivos mediante división protegida frente a cantidad cero. |
| `silver.erp_cust_az12` | `bronze.erp_cust_az12` | Elimina el prefijo `NAS` del identificador cuando existe; convierte nacimientos futuros en nulo; normaliza género. |
| `silver.erp_loc_a101` | `bronze.erp_loc_a101` | Elimina guiones del identificador; normaliza `DE`, `US` y `USA`; recorta países y sustituye países vacíos o nulos por `n/a`. |
| `silver.erp_px_cat_g1v2` | `bronze.erp_px_cat_g1v2` | Copia código de categoría, categoría, subcategoría y mantenimiento sin transformación de negocio. |

Todas las tablas Silver añaden `dwh_create_date` mediante su valor predeterminado `GETDATE()`. Las comprobaciones de fechas e importes posteriores siguen siendo necesarias: las reglas de transformación no garantizan por sí solas la validez de todos los datos.

## Construcción de Gold

| Vista | Dependencias directas | Regla principal |
|---|---|---|
| `gold.dim_customers` | `silver.crm_cust_info`, `silver.erp_cust_az12`, `silver.erp_loc_a101` | CRM como base; enriquecimiento ERP con `LEFT JOIN`; prioridad del género CRM salvo `n/a` o nulo; clave calculada con `ROW_NUMBER()`. |
| `gold.dim_products` | `silver.crm_prd_info`, `silver.erp_px_cat_g1v2` | Solo versiones vigentes; clasificación ERP mediante `LEFT JOIN`; clave calculada con `ROW_NUMBER()`. |
| `gold.fact_sales` | `silver.crm_sales_details`, `gold.dim_customers`, `gold.dim_products` | Conserva líneas de venta y obtiene las claves de las dimensiones por código de producto e identificador de cliente. |

## Controles de calidad vinculados al flujo

| Archivo | Controles presentes | Interpretación |
|---|---|---|
| [quality_checks_silver.sql](../tests/quality_checks_silver.sql) | Identificadores nulos o duplicados de clientes y productos; espacios en campos seleccionados; coste nulo o negativo; orden de fechas; coherencia importe/cantidad/precio; nacimientos fuera de rango; revisión de valores distintos. | Las consultas de incidencias esperan cero filas; las consultas `SELECT DISTINCT` permiten revisar dominios y sí devuelven valores. |
| [quality_checks_gold.sql](../tests/quality_checks_gold.sql) | Duplicados en `customer_key` y `product_key`; ventas sin correspondencia con alguna dimensión. | Las tres consultas esperan cero filas. |

Aunque está dentro del archivo de calidad Silver, la comprobación de fechas numéricas de vencimiento consulta `bronze.crm_sales_details.sls_due_dt`. Las pruebas de unicidad Gold sobre `ROW_NUMBER()` no sustituyen la validación de las claves de negocio ni de la cardinalidad de las uniones.

Fuente: [procedimiento Silver](../scripts/silver/proc_load_silver.sql), [DDL Silver](../scripts/silver/ddl_silver.sql) y [DDL Gold](../scripts/gold/ddl_gold.sql).
