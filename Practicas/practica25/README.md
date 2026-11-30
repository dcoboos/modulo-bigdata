# Práctica 25 — ETL en Azure Databricks con Scala

Pipeline de TechVentas S.L.: generación reproducible de 100 clientes, 20 productos y 2000 ventas de 2024; arquitectura Medallion; Delta Lake; Unity Catalog y análisis en Power BI.

## Estado de la entrega

Workspace Azure desplegado: databricks-techventas-daniel, Hybrid Premium, France Central, grupo rg-databricks-curso. Código preparado y revisado estáticamente. Cluster curso-scala-etl configurado con Runtime 16.4 LTS / Scala 2.13, Single node y terminación a los 30 minutos. El arranque en France Central está bloqueado por cuota de CPU de la familia DAv7 (límite 0, necesarios 4). Notebook único y cinco notebooks importados en Databricks. Pendiente de resolver la cuota/región, ejecutar el ETL, cargar datos en el PBIX y publicar en GitHub. No se incluyen resultados ni capturas de ejecuciones que no se hayan realizado.

## Archivos

- [ETL_TechVentas.ipynb](ETL_TechVentas.ipynb): notebook único en formato Jupyter, lenguaje Scala, sin salidas de ejecución.
- [ETL_TechVentas.scala](ETL_TechVentas.scala): notebook fuente importable en Databricks.
- [notebooks/](notebooks/): cinco notebooks independientes, organizados como el enunciado.
- [powerbi/GUIA.md](powerbi/GUIA.md): conexión, medidas, visuales y limitaciones de los filtros.
- [powerbi/medidas.dax](powerbi/medidas.dax): medidas del informe.
- [powerbi/TechVentas-tema.json](powerbi/TechVentas-tema.json): tema de colores importable.
- [evidencias/](evidencias/): destino para las dos capturas reales.
- Dashboard_TechVentas.pbix: generado desde Power BI Desktop; pendiente de conectar y cargar los datos reales.

## Ejecutar

1. Crear el workspace Hybrid con Unity Catalog en una región permitida por la suscripción, según la comprobación de la Fase 0 del enunciado.
2. Crear el cluster clásico curso-scala-etl, Single node, Runtime 16.4 LTS con Scala 2.13 y terminación automática a los 30 minutos. Elegir una VM de 4 vCPU permitida por la suscripción.
3. Importar ETL_TechVentas.scala y ejecutar todas las celdas, o importar los cinco notebooks y ejecutar en orden 01 → 02 → 03 → 04 → 05. Elegir una de las dos opciones para evitar repetir el proceso.
4. Comprobar el informe de calidad, las cuatro tablas Gold, el historial Delta, el MERGE y OPTIMIZE. La última fase recalcula Gold con el estado final de Silver.
5. Conectar Power BI en modo Import, crear el informe y guardar Dashboard_TechVentas.pbix en esta carpeta.
6. Guardar las dos capturas reales con los nombres de evidencias/README.md.
7. Subir esta carpeta al repositorio y comprobar en GitHub que se ven el notebook, el PBIX y las capturas.

El catálogo se detecta mediante current_catalog(). Las tablas se guardan en los esquemas bronze, silver y gold de ese catálogo; los CSV raw y la copia Delta Bronze se escriben en /Volumes/<catalog>/default/techventas. La ejecución sobrescribe las tablas de la práctica.

## Decisiones y correcciones

- Selección Silver con columnas Spark, evitando mezclar String y Column en select.
- Números CSV con punto decimal independientemente del idioma del equipo.
- Duplicados resueltos mediante un orden estable por los campos de negocio.
- Clientes únicos calculados por cliente_id, pues varios clientes pueden compartir nombre.
- Facturación leída como Double, coherente con el tipo del cálculo.
- Comprobaciones de IDs únicos, importes, fechas, integridad referencial y conciliación de facturación Gold.
- Gold se recalcula después del MERGE para mantener la coherencia del dashboard.

## Entrega

Repositorio existente: https://github.com/dcoboos/modulo-bigdata

Ruta prevista en GitHub: https://github.com/dcoboos/modulo-bigdata/tree/main/Practicas/practica25

El enlace de la carpeta solo será válido como entrega cuando los cambios estén publicados y se hayan añadido el PBIX y las dos capturas. No subir tokens ni credenciales. Al terminar la sesión, detener el cluster según el enunciado.

## Proyecto fuente de Power BI

[powerbi/entrega/Dashboard_TechVentas.pbip](powerbi/entrega/Dashboard_TechVentas.pbip) contiene el modelo y los nueve visuales. El proyecto corregido abre en Desktop y muestra los nueve visuales y las cuatro tablas. Falta configurar la conexión a Azure y actualizar los datos. Después se debe guardar como Dashboard_TechVentas.pbix; el proyecto fuente no sustituye ese archivo de entrega.
