# Ejercicio 1. Azure SQL Database → ADLS Gen2 con Azure Data Factory

Estado: completado. Copia y publicación verificadas, ejecución publicada Succeeded y trigger diario Started. La primera ejecución programada será el 24/11/2026 a las 08:00 UTC; todavía no ha ocurrido.

Fecha: 23/11/2026. Enunciado: [clase-23-introd-a-big-data.md](teoria/clase-23-introd-a-big-data.md).

## Recursos utilizados

| Recurso | Nombre / configuración |
| --- | --- |
| Suscripción | Azure for Students |
| Grupo | `rg-practica1` |
| Región | Germany West Central |
| Servidor SQL | `server-practica1-dc231126` |
| Base de datos | `sqldb-ventas`, oferta Free, exceso de consumo desactivado |
| Autenticación SQL | Exclusiva Microsoft Entra, elegida por el usuario |
| Data Lake | `stadlspractica1dc231126`, Standard, LRS, HNS habilitado |
| Contenedor | `datalake`, privado |
| Data Factory | `adf-practica1-dc231126`, V2, sin repositorio Git |
| Linked Services | `ls_azure_sql_ventas`, `ls_adls_practica1` |
| Datasets | `ds_sql_vw_ventas_extraccion`, `ds_adls_raw_ventas_csv` |
| Pipeline | `pl_sql_ventas_to_adls_raw` |
| Actividad | `cp_vw_ventas_to_raw` |

## Resultado comprobado

| Comprobación | Resultado real |
| --- | --- |
| Clientes / productos / tiendas / ventas | 10 / 12 / 4 / 30 |
| Filas de la vista de extracción | 30 |
| Pruebas de conexión SQL y ADLS | Connection successful |
| Validación de pipeline y fábrica | Sin errores |
| Publicación | Successfully published, cinco recursos |
| Debug | Succeeded |
| Run ID | `65bfd2db-13f0-4826-9054-205f9a642199` |
| Filas leídas / copiadas | 30 / 30 |
| Archivos escritos | 1 |
| Bytes leídos / escritos | 14 096 / 11 316 |
| Duración de copia | 13 segundos |
| Errores de Copy | `[]` |
| Validación local del CSV | 30 filas, 31 columnas, 30 VentaId distintos |

Archivo generado en Azure:

```text
datalake/raw/ventas/fecha_carga=2026-11-23/ventas_20261123_164551.csv
```

Copia descargada: [ventas_20261123_164551.csv](ejercicios/EJER1/resultados/ventas_20261123_164551.csv).

La columna `FechaExtraccionUtc` contiene `2026-11-23 16:46:03.6857317`. SHA-256 del CSV: `f2bdaba6165c906160d8bbace6fb809b4350c3ea27f947cb1e1b64fd93e849c3`.

La verificación automática de consistencia de ADF figura como `NotVerified`; se han comprobado separadamente el recuento SQL, las métricas Copy y el CSV descargado.

## Archivos de la solución

- [Modelo relacional y datos](ejercicios/EJER1/01-modelo-ventas.sql). Este script reinicia los objetos de la práctica si ya existen; se ejecutó en la base recién creada.
- [Consulta de validación de recuentos](ejercicios/EJER1/02-validacion.sql).
- [Permiso SQL para la identidad de ADF](ejercicios/EJER1/03-permisos-adf.sql).
- [Dataset CSV parametrizado](ejercicios/EJER1/ds_adls_raw_ventas_csv.json).
- [Pipeline de copia](ejercicios/EJER1/pl_sql_ventas_to_adls_raw.json).
- [Salida real del Debug](ejercicios/EJER1/debug-output.json).
- [Validación local del CSV](ejercicios/EJER1/resultados/validacion-csv.json).

## Decisiones de implementación

Se utilizó Microsoft Entra por indicación del usuario. La identidad de ADF tiene SELECT exclusivamente sobre `etl.vw_ventas_extraccion` y el rol Storage Blob Data Contributor exclusivamente sobre el contenedor `datalake`. El usuario confirmó ambos permisos y la autorización de su IP actual en el firewall del servidor.

La consulta de extracción conserva las 30 líneas y añade la fecha UTC de extracción:

```sql
SELECT *, SYSUTCDATETIME() AS FechaExtraccionUtc
FROM etl.vw_ventas_extraccion;
```

El dataset de destino usa `pDirectorio` y `pArchivo`. El pipeline proporciona:

```text
@concat('raw/ventas/fecha_carga=',formatDateTime(utcNow(),'yyyy-MM-dd'))
@concat('ventas_',formatDateTime(utcNow(),'yyyyMMdd_HHmmss'),'.csv')
```

## Pasos realizados y capturas reales

Suscripción verificada: [captura](capturas/comun/01-suscripcion.png).

### Paso 1. Configurar el grupo de recursos

Se indicó rg-practica1 y Germany West Central.

![Configurar el grupo de recursos](capturas/EJER1/01-grupo-configuracion.png)

### Paso 2. Crear el grupo

Notifications confirmó la creación correcta.

![Crear el grupo](capturas/EJER1/02-grupo-creado.png)

### Paso 3. Preparar el servidor SQL

Se eligió Microsoft Entra-only con la cuenta administradora del usuario.

![Preparar el servidor SQL](capturas/EJER1/03-servidor-entra.png)

### Paso 4. Revisar la oferta SQL

Se comprobó Free y Overage billing Disabled; el usuario autorizó crear el recurso y aceptar sus términos.

![Revisar la oferta SQL](capturas/EJER1/04-sql-revision.png)

### Paso 5. Lanzar el despliegue SQL

Azure inició la creación del servidor y la base de datos.

![Lanzar el despliegue SQL](capturas/EJER1/05-sql-desplegando.png)

### Paso 6. Configurar el Data Lake

Se eligió rendimiento Standard y redundancia LRS.

![Configurar el Data Lake](capturas/EJER1/06-adls-lrs.png)

### Paso 7. Habilitar HNS

El espacio de nombres jerárquico convierte la cuenta en ADLS Gen2.

![Habilitar HNS](capturas/EJER1/07-adls-jerarquico.png)

### Paso 8. Revisar ADLS

Se verificaron grupo, región, nombre, LRS y HNS antes de desplegar.

![Revisar ADLS](capturas/EJER1/08-adls-revision.png)

### Paso 9. Preparar Data Factory

Se dejó Configure Git later activado.

![Preparar Data Factory](capturas/EJER1/09-adf-git.png)

### Paso 10. Revisar ADF

Se comprobó versión V2, nombre y región del laboratorio.

![Revisar ADF](capturas/EJER1/10-adf-revision.png)

### Paso 11. Verificar los despliegues

Notifications y la página de despliegue confirmaron la finalización correcta de SQL, ADLS y ADF.

![Verificar los despliegues](capturas/EJER1/11-sql-adls-desplegados.png)

### Paso 12. Configurar datalake

Se indicó el nombre y se mantuvo el acceso privado.

![Configurar datalake](capturas/EJER1/12-contenedor-configuracion.png)

### Paso 13. Crear datalake

El filesystem apareció en la lista de contenedores.

![Crear datalake](capturas/EJER1/13-contenedor-creado.png)

### Paso 14. Verificar SQL Online

La base quedó disponible y la facturación por exceso siguió desactivada.

![Verificar SQL Online](capturas/EJER1/14-sql-online.png)

### Paso 15. Diagnosticar conectividad

El editor indicó que la IP actual no estaba autorizada.

![Diagnosticar conectividad](capturas/EJER1/15-sql-ip-bloqueada.png)

### Paso 16. Autorizar la IP del equipo

Tras la confirmación del usuario, Azure confirmó la actualización de la regla.

![Autorizar la IP del equipo](capturas/EJER1/16-firewall-actualizado.png)

### Paso 17. Verificar base e identidad

DB_NAME y ORIGINAL_LOGIN confirmaron la base y la cuenta Entra.

![Verificar base e identidad](capturas/EJER1/17-sql-conexion-verificada.png)

### Paso 18. Preparar el script SQL

Se pegó el script del enunciado en el editor de consultas.

![Preparar el script SQL](capturas/EJER1/18-modelo-sql-preparado.png)

### Paso 19. Ejecutar el modelo

Se crearon tablas, datos y vista; la ejecución terminó con Succeeded.

![Ejecutar el modelo](capturas/EJER1/19-modelo-creado.png)

### Paso 20. Validar las entidades

Se verificaron 10 clientes, 12 productos, 4 tiendas, 30 ventas y 30 filas de la vista.

![Validar las entidades](capturas/EJER1/20-recuentos-verificados.png)

### Paso 21. Conceder lectura SQL a ADF

Se creó el EXTERNAL_USER de ADF y se concedió SELECT sobre la vista autorizada.

![Conceder lectura SQL a ADF](capturas/EJER1/21-permiso-sql-adf.png)

### Paso 22. Revisar alcance de almacenamiento

Se preparó Storage Blob Data Contributor con alcance exclusivo al contenedor datalake.

![Revisar alcance de almacenamiento](capturas/EJER1/22-rol-adf-contenedor.png)

### Paso 23. Asignar el rol a ADF

Azure confirmó Added Role assignment para la identidad de la fábrica.

![Asignar el rol a ADF](capturas/EJER1/23-rol-asignado.png)

### Paso 24. Abrir Studio

ADF mostró Succeeded y se abrió Launch studio.

![Abrir Studio](capturas/EJER1/24-adf-desplegado.png)

### Paso 25. Crear conexión SQL

La conexión con identidad administrada devolvió Connection successful.

![Crear conexión SQL](capturas/EJER1/25-sql-linkedservice-test.png)

### Paso 26. Crear conexión ADLS

Se probó la ruta datalake con identidad administrada: Connection successful.

![Crear conexión ADLS](capturas/EJER1/26-adls-linkedservice-test.png)

### Paso 27. Crear dataset SQL

Se seleccionó etl.vw_ventas_extraccion e importó su esquema.

![Crear dataset SQL](capturas/EJER1/27-dataset-sql.png)

### Paso 28. Crear dataset CSV

Se configuró UTF-8, cabecera y contenedor datalake, sin importar un archivo todavía inexistente.

![Crear dataset CSV](capturas/EJER1/28-dataset-csv.png)

### Paso 29. Parametrizar el destino

La carpeta y el nombre de archivo se vincularon a pDirectorio y pArchivo.

![Parametrizar el destino](capturas/EJER1/29-dataset-csv-parametros.png)

### Paso 30. Validar el pipeline

La actividad Copy y las expresiones pasaron la validación sin errores.

![Validar el pipeline](capturas/EJER1/30-pipeline-validado.png)

### Paso 31. Iniciar Debug

Se obtuvo el identificador de ejecución y se esperó a su finalización.

![Iniciar Debug](capturas/EJER1/31-debug-iniciado.png)

### Paso 32. Validar todos los recursos

La fábrica completa pasó la validación sin errores.

![Validar todos los recursos](capturas/EJER1/32-fabrica-validada.png)

### Paso 33. Publicar cinco recursos

Se publicaron los dos Linked Services, los dos datasets y el pipeline.

![Publicar cinco recursos](capturas/EJER1/33-publicacion-recursos.png)

### Paso 34. Verificar ejecución correcta

Pipeline y actividad Copy terminaron con Succeeded.

![Verificar ejecución correcta](capturas/EJER1/34-debug-succeeded.png)

### Paso 35. Verificar las métricas

Se comprobaron 30 filas leídas, 30 copiadas, un archivo y ningún error.

![Verificar las métricas](capturas/EJER1/35-debug-metricas.png)

### Paso 36. Verificar el archivo en ADLS

Se localizó el CSV en la carpeta de fecha, se descargó y se comprobaron sus registros localmente.

![Verificar el archivo en ADLS](capturas/EJER1/36-csv-generado.png)



### Paso 37. Inspeccionar el CSV en Azure

Se abrió la pestaña Edit del blob para comprobar su cabecera y registros. El archivo descargado se validó localmente con 30 filas, 31 columnas y 30 identificadores únicos.

![Contenido del CSV](capturas/EJER1/37-csv-contenido.png)

### Paso 38. Configurar trigger diario

Se creó `trg_diario_ventas`: frecuencia diaria, inicio el 24/11/2026 a las 08:00 UTC (09:00 de Madrid en esa fecha), con activación al publicar. No se ha observado aún una ejecución programada: el primer horario es futuro.

![Configuración diaria](capturas/EJER1/38-trigger-diario.png)

### Paso 39. Ejecutar la versión publicada

Se usó Trigger now para lanzar la configuración publicada. Esta ejecución manual es distinta de Debug y no acredita una ejecución futura del horario diario.

![Trigger now](capturas/EJER1/39-trigger-now.png)

### Paso 40. Consultar Monitor

Se localizó la ejecución publicada con Run ID `39925199-402a-4e0b-94aa-635f2ea96149`, inicialmente In progress y con origen Manual trigger.

![Monitor de la ejecución publicada](capturas/EJER1/40-monitor-triggered.png)

### Paso 41. Verificar el trigger activo

La pantalla Manage → Triggers muestra `trg_diario_ventas` como Schedule, estado Started y un pipeline relacionado.

![Trigger Started](capturas/EJER1/41-trigger-started.png)

### Paso 42. Diagnosticar un timeout SQL

El primer intento de Copy en la ejecución publicada devolvió `SqlFailedToConnect`: el servidor proporcionó información de enrutamiento cuando el tiempo de conexión ya había expirado. La actividad tenía un reintento configurado y Studio mostró después una notificación Run Succeeded; se está verificando el resultado final en Monitor.

![Detalle del timeout](capturas/EJER1/42-timeout-publicado.png)

### Paso 43. Ampliar el tiempo de conexión

Se configuró Connect timeout = 120 segundos en `ls_azure_sql_ventas`, conservando la autenticación administrada y el cifrado. La prueba devolvió Connection successful y la modificación se guardó y publicó correctamente.

La propiedad `connectTimeout` está documentada en [Microsoft Learn](https://learn.microsoft.com/en-us/azure/data-factory/connector-azure-sql-database).

![Timeout de conexión de 120 segundos](capturas/EJER1/43-timeout-120.png)

### Paso 44. Verificar el resultado final en Monitor

La ejecución publicada `39925199-402a-4e0b-94aa-635f2ea96149` terminó en Succeeded tras su reintento, con duración total de 2 min 2 s. El éxito corresponde al reintento de la configuración anterior; el timeout de 120 segundos se publicó posteriormente y su prueba de conexión fue correcta.

![Ejecución publicada Succeeded](capturas/EJER1/44-monitor-succeeded.png)

### Paso 45. Revisar Trigger runs

No hay ejecuciones de horario todavía. El trigger está Started y su primer horario es el 24/11/2026 a las 08:00 UTC. Trigger now se acredita como Manual trigger en Pipeline runs.

![Trigger runs sin ejecuciones futuras](capturas/EJER1/45-trigger-runs-futuro.png)
