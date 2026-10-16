# Convenciones de nombres

**Propósito:** mantener nombres consistentes que permitan reconocer la capa, el origen y la función de cada objeto.

## Reglas generales

- Usar `snake_case`, minúsculas y términos en inglés para objetos SQL y columnas.
- Evitar espacios, tildes y palabras reservadas en identificadores.
- Referenciar objetos con su esquema: `silver.crm_cust_info`, `gold.fact_sales`.
- Mantener los nombres originales de los ficheros fuente para facilitar su trazabilidad.
- Usar descripciones de negocio en Gold y conservar los identificadores técnicos del origen en Bronze y Silver.

## Patrones del proyecto

| Elemento | Patrón o regla | Ejemplo existente |
|---|---|---|
| Esquema | Nombre de la capa. | `bronze`, `silver`, `gold` |
| Tabla Bronze o Silver | `<sistema_origen>_<entidad>` | `crm_cust_info`, `erp_loc_a101` |
| Dimensión Gold | `dim_<entidad_plural>` | `dim_customers`, `dim_products` |
| Hechos Gold | `fact_<proceso>` | `fact_sales` |
| Vista de informe futura | `report_<tema>` | `report_sales_monthly` — ejemplo propuesto, no implementado. |
| Procedimiento de carga | `<esquema>.load_<capa>` | `bronze.load_bronze`, `silver.load_silver` |
| Clave técnica Gold | `<entidad_singular>_key` | `customer_key`, `product_key` |
| Identificador del origen en Gold | `<entidad_singular>_id` | `customer_id`, `product_id` |
| Código de negocio en Gold | `<entidad_singular>_number` | `customer_number`, `product_number` |
| Columna técnica | Prefijo `dwh_`. | `dwh_create_date` |
| Fecha de negocio en Gold | Nombre descriptivo terminado en `_date`. | `order_date`, `birthdate`, `start_date` |
| DDL por capa | `scripts/<capa>/ddl_<capa>.sql` | `scripts/gold/ddl_gold.sql` |
| Procedimiento en archivo | `scripts/<capa>/proc_load_<capa>.sql` | `scripts/silver/proc_load_silver.sql` |
| Controles de calidad | `tests/quality_checks_<capa>.sql` | `tests/quality_checks_gold.sql` |
| Documentación | Markdown con nombres descriptivos en `docs/`. | `data_catalog.md`, `data_model.md` |

## Nombres heredados y excepciones

Los prefijos `cst_`, `prd_` y `sls_` se conservan en CRM Bronze/Silver porque proceden del sistema origen. Los códigos ERP `az12`, `a101` y `g1v2` también se mantienen para facilitar el seguimiento.

La regla `_key` tiene un significado específico en Gold: identifica la clave técnica calculada. En Silver, `cst_key` y `prd_key` son nombres heredados y representan códigos de negocio; no son las claves técnicas Gold.

La base de datos mantiene el nombre existente `DataWarehouse`. El trabajo `DWH - Carga diaria` y su programación `Diario 06:00` mantienen sus nombres operativos en español. Los CSV ERP conservan sus nombres de origen en mayúsculas; los procedimientos los referencian en minúsculas.

La columna de mantenimiento se llama **`maintenance`** en el SQL y en el catálogo. Utilizar ese mismo nombre en diagramas y consultas evita divergencias documentales.

Fuente: [DDL Bronze](../scripts/bronze/ddl_bronze.sql), [DDL Silver](../scripts/silver/ddl_silver.sql), [DDL Gold](../scripts/gold/ddl_gold.sql) y [trabajo diario](../scripts/job_carga_diaria.sql).
