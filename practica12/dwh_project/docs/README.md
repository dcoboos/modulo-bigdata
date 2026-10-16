# Documentación del Data Warehouse

Documentación de la sección 12 de la práctica, elaborada a partir de los scripts del proyecto. Describe el código disponible; no acredita la ejecución de las cargas ni de los controles.

## Entregables

| Documento | Contenido | Destinatarios |
|---|---|---|
| [Diagrama de arquitectura](architecture.md) | Fuentes, capas, consumo y operación diaria. | Todo el equipo |
| [Diagrama de flujo y linaje](data_flow.md) | Recorrido de los seis CSV hasta las vistas Gold y transformaciones principales. | Ingenieros de datos |
| [Diagrama de integración](integration_model.md) | Relaciones entre fuentes y normalización de claves. | Ingenieros de datos |
| [Modelo de datos](data_model.md) | Esquema en estrella, granularidad y claves lógicas. | Analistas |
| [Catálogo de datos](data_catalog.md) | Columnas Gold, tipos, descripciones, ejemplos y origen Silver. | Analistas y negocio |
| [Convenciones de nombres](naming_conventions.md) | Reglas para esquemas, tablas, vistas, columnas y procedimientos. | Todo el equipo |

Los diagramas están escritos en Mermaid dentro de los archivos Markdown y pueden visualizarse con un visor compatible.

## Scripts de referencia

| Función | Archivo |
|---|---|
| Crear la base de datos y los esquemas | [init_database.sql](../scripts/init_database.sql) |
| Crear tablas Bronze | [ddl_bronze.sql](../scripts/bronze/ddl_bronze.sql) |
| Cargar CSV en Bronze | [proc_load_bronze.sql](../scripts/bronze/proc_load_bronze.sql) |
| Crear tablas Silver | [ddl_silver.sql](../scripts/silver/ddl_silver.sql) |
| Transformar Bronze en Silver | [proc_load_silver.sql](../scripts/silver/proc_load_silver.sql) |
| Crear vistas Gold | [ddl_gold.sql](../scripts/gold/ddl_gold.sql) |
| Configurar y lanzar el trabajo diario | [job_carga_diaria.sql](../scripts/job_carga_diaria.sql) |
| Revisar calidad Silver | [quality_checks_silver.sql](../tests/quality_checks_silver.sql) |
| Revisar calidad Gold | [quality_checks_gold.sql](../tests/quality_checks_gold.sql) |

## Documentar y versionar

Los diagramas y el catálogo se mantienen junto al código. Un cambio de columnas, uniones, transformaciones o programación debe actualizar el documento correspondiente en el mismo cambio de versión.

Desde la raíz de un repositorio Git ya configurado, se puede registrar esta entrega con:

```bash
git status
git add dwh_project/docs/
git diff --cached
git commit -m "Docs: documentar arquitectura, linaje y modelo del DWH"
```

Las rutas del ejemplo suponen que el repositorio contiene la carpeta `dwh_project`. Si la raíz del repositorio es esa carpeta, utiliza `git add docs/`.

Estos comandos son una guía de entrega: esta tarea no ha inicializado un repositorio ni creado un commit.
