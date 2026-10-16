# Diagrama de arquitectura

**Propósito:** mostrar cómo se obtienen, transforman y consultan los datos del Data Warehouse.

```mermaid
flowchart LR
    CRM["CRM: CSV de clientes, productos y ventas"]
    ERP["ERP: CSV de clientes, ubicaciones y categorías"]
    subgraph DWH["SQL Server · DataWarehouse"]
        B["Bronze · 6 tablas<br/>Ingesta de datos de origen"]
        S["Silver · 6 tablas<br/>Limpieza y normalización"]
        G["Gold · 3 vistas<br/>Clientes, productos y ventas"]
        B -->|"silver.load_silver"| S
        S -->|"Consultas de las vistas"| G
    end
    CRM -->|"bronze.load_bronze · BULK INSERT"| B
    ERP -->|"bronze.load_bronze · BULK INSERT"| B
    G --> C["Consumo analítico<br/>Consultas SQL e informes"]
    A["SQL Server Agent<br/>DWH - Carga diaria · 06:00"]
    A -.->|"Paso 1: recarga Bronze"| B
    A -.->|"Paso 2: recarga Silver"| S
    S -.-> QS["quality_checks_silver.sql<br/>Ejecución independiente"]
    G -.-> QG["quality_checks_gold.sql<br/>Ejecución independiente"]
```

## Componentes

| Componente | Implementación | Responsabilidad |
|---|---|---|
| Fuentes CRM | `datasets/source_crm/cust_info.csv`, `prd_info.csv`, `sales_details.csv` | Clientes, productos y líneas de venta. |
| Fuentes ERP | `datasets/source_erp/CUST_AZ12.csv`, `LOC_A101.csv`, `PX_CAT_G1V2.csv` | Datos demográficos, países y clasificación de productos. |
| Bronze | Esquema `bronze` | Almacenar los datos de origen con los tipos definidos en el DDL, antes de la limpieza de negocio. |
| Silver | Esquema `silver` | Depurar clientes, normalizar códigos, convertir fechas y corregir determinados importes. |
| Gold | Esquema `gold` | Exponer el modelo analítico mediante `dim_customers`, `dim_products` y `fact_sales`. |
| Orquestación | Trabajo `DWH - Carga diaria` en SQL Server Agent; configuración en `msdb`. | Ejecutar Bronze y después Silver diariamente a las 06:00, según la hora del servidor. |
| Consumo | Consultas SQL e informes sobre Gold. | Analizar ventas, clientes y productos. El código revisado no configura una herramienta BI concreta. |

## Funcionamiento

Las cargas Bronze y Silver son completas: cada tabla se vacía con `TRUNCATE TABLE` y vuelve a cargarse. Gold contiene vistas, por lo que consulta Silver sin un paso adicional de carga o refresco materializado.

`init_database.sql` crea `DataWarehouse` y sus tres esquemas. Si la base ya existe, la elimina y la recrea: es un script de inicialización destructivo, no forma parte de la recarga diaria.

El trabajo diario contiene dos pasos: `EXEC bronze.load_bronze;` y `EXEC silver.load_silver;`. Los controles de calidad no están incluidos como pasos del trabajo y deben ejecutarse por separado tras finalizar Silver. El archivo del trabajo también incluye una llamada a `sp_start_job` y una consulta del historial.

## Observaciones operativas del código actual

- Los procedimientos capturan errores mediante `TRY/CATCH` y los muestran con `PRINT`, sin `THROW`. El trabajo está configurado para detenerse ante errores, pero los errores capturados pueden no llegar a Agent como fallos del paso.
- Los `BULK INSERT` utilizan rutas absolutas dentro de la carpeta OneDrive del proyecto. El comentario del trabajo menciona `C:\sql\dwh_project\datasets`; los permisos deben corresponder a la ruta realmente utilizada y a la identidad que ejecute la carga.
- No se define una transacción que abarque toda la recarga. Los consumidores deben consultar después de finalizar la carga para evitar leer tablas vacías o parcialmente actualizadas.

Fuente: [inicialización](../scripts/init_database.sql), [carga Bronze](../scripts/bronze/proc_load_bronze.sql), [carga Silver](../scripts/silver/proc_load_silver.sql), [vistas Gold](../scripts/gold/ddl_gold.sql) y [trabajo diario](../scripts/job_carga_diaria.sql).
