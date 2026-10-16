# Diagrama de integración

**Propósito:** explicar las relaciones entre CRM y ERP y cómo se adaptan sus claves para construir Gold.

El diagrama utiliza nombres de las tablas Silver, donde las claves ya están normalizadas. Las líneas representan condiciones de unión, no restricciones físicas declaradas en la base de datos.

```mermaid
flowchart LR
    AZ["silver.erp_cust_az12<br/>cid, bdate, gen"]
    CI["silver.crm_cust_info<br/>cst_id, cst_key"]
    LOC["silver.erp_loc_a101<br/>cid, cntry"]
    SD["silver.crm_sales_details<br/>sls_cust_id, sls_prd_key"]
    PI["silver.crm_prd_info<br/>prd_key, cat_id, prd_end_dt"]
    CAT["silver.erp_px_cat_g1v2<br/>id, cat, subcat, maintenance"]
    CI ---|"cst_key = cid"| AZ
    CI ---|"cst_key = cid"| LOC
    SD ---|"sls_cust_id = cst_id"| CI
    SD ---|"sls_prd_key = prd_key · producto vigente"| PI
    PI ---|"cat_id = id"| CAT
```

## Adaptación de claves de origen

| Relación | Diferencia en origen | Transformación en Silver | Condición utilizada para construir Gold |
|---|---|---|---|
| Cliente CRM ↔ Cliente ERP AZ12 | `AW00011000` frente a `NASAW00011000`. | En AZ12, elimina `NAS` cuando el identificador empieza por ese prefijo. | `ci.cst_key = ca.cid` |
| Cliente CRM ↔ Ubicación ERP | `AW00011000` frente a `AW-00011000`. | En ubicaciones, `REPLACE(cid, '-', '')`. | `ci.cst_key = la.cid` |
| Venta ↔ Cliente CRM | La venta referencia el identificador numérico, no el código alfanumérico. | Conserva `sls_cust_id` y `cst_id`. | `sd.sls_cust_id = cu.customer_id` |
| Venta ↔ Producto CRM | `FR-R92B-58` frente a `CO-RF-FR-R92B-58`. | Extrae desde el carácter 7 de `bronze.crm_prd_info.prd_key`. | `sd.sls_prd_key = pr.product_number` |
| Producto CRM ↔ Categoría ERP | La categoría está embebida en el código CRM: `CO-RF`; en ERP es `CO_RF`. | Extrae los cinco primeros caracteres y sustituye guiones por guiones bajos. | `pn.cat_id = pc.id` |

Los ejemplos ilustran el formato de las claves; las condiciones reflejan las expresiones SQL actuales.

## Cardinalidades previstas

| Relación | Cardinalidad esperada | Condición necesaria |
|---|---|---|
| Cliente CRM → Datos demográficos ERP | Cada cliente tiene cero o una coincidencia. | `erp_cust_az12.cid` debe ser único. |
| Cliente CRM → Ubicación ERP | Cada cliente tiene cero o una coincidencia. | `erp_loc_a101.cid` debe ser único. |
| Producto vigente → Categoría ERP | Cada producto tiene cero o una categoría coincidente. | `erp_px_cat_g1v2.id` debe ser único. |
| Línea de venta → Cliente | Cada línea tiene cero o un cliente coincidente. | La dimensión debe tener un único registro por `customer_id`. |
| Línea de venta → Producto vigente | Cada línea tiene cero o un producto coincidente. | La dimensión debe tener un único registro por `product_number`. |

Las vistas utilizan `LEFT JOIN`: conservan el cliente, producto o venta aunque falte el enriquecimiento correspondiente. Si hay varias coincidencias, la unión puede multiplicar filas. El DDL no impone estas cardinalidades con restricciones.

## Reglas de integración de negocio

- El CRM es la base de clientes. Los registros exclusivos de ERP no generan clientes nuevos en Gold.
- Para género se usa el valor CRM si es distinto de `n/a`; si es `n/a` o nulo, se usa ERP y, si este es nulo, `n/a`.
- Gold solo incluye productos con `prd_end_dt IS NULL`. Las ventas se vinculan a la versión vigente por código; no se busca la versión histórica según la fecha de venta.
- Categoría, subcategoría y mantenimiento pueden quedar nulos cuando no existe categoría ERP.
- Las claves `customer_key` y `product_key` se calculan en Gold; no proceden directamente de los CSV.

Fuente: [transformaciones Silver](../scripts/silver/proc_load_silver.sql) y [uniones Gold](../scripts/gold/ddl_gold.sql).
