# Puntualidad y cancelaciones en una red de autobuses

Proyecto final DP-750 de ingeniería de datos. Una empresa ficticia recibe lotes con las salidas programadas y reales de sus autobuses. El equipo de operaciones necesita medir puntualidad y cancelaciones, y poder incorporar correcciones sin duplicar servicios. El equipo de datos necesita detectar registros que no cumplen las reglas de negocio.

## Arquitectura

```mermaid
flowchart LR
    A["CSV sintético (lotes 1 y 2)"] --> B["Bronze · servicios_raw (Delta)"]
    B --> C["Silver · servicios vigentes (Delta)"]
    B --> D["Silver · vista de rechazos"]
    C --> E["Gold · vistas de operación"]
    B --> F["Gold · vista de calidad"]
```

Se usan tres esquemas dedicados en un catálogo de Unity Catalog y tablas Delta administradas. El notebook contiene los dos CSV como texto para que la práctica se pueda importar y ejecutar sin subir archivos adicionales. Los datos son ficticios y no hay dependencias de Azure ni de servicios externos. La ejecución se hace por lotes, uno después del otro. Se asume que cada número de lote identifica una entrega inmutable.

## Ejecutar en Databricks Free Edition

1. Descomprime el ZIP. En **Workspace**, abre una carpeta y selecciona **Import**. Elige `notebooks/dp750_puntualidad.ipynb`.
2. Abre el notebook, selecciona **Serverless** y ejecuta la primera celda de código. El widget **catalogo** toma el catálogo activo. Si no tienes permiso para crear esquemas, selecciona un catálogo de Unity Catalog donde tengas ese permiso y vuelve a ejecutar la celda.
3. Mantén `dp750_bus_demo` como prefijo en el primer ensayo. Para repetir toda la demo, cambia el widget **prefijo** a un valor nuevo, como `dp750_bus_ensayo2`. Los nombres de los tres esquemas se generan a partir de él.
4. Ejecuta en orden desde la primera celda hasta **Primera carga**. Guarda una captura de Silver. Continúa con **Segunda carga y reintento** y guarda las salidas de Silver, rechazos y vistas Gold. La última celda muestra el historial Delta. Si falla una comprobación, conserva el mensaje de la celda para el diagnóstico.

## Modelo y reglas

| Capa | Objeto | Granularidad |
|---|---|---|
| Bronze | `servicios_raw` | Una fila de texto por lote y posición en el CSV |
| Silver | `servicios` | Una fila por servicio con la versión válida más alta procesada |
| Silver | `registros_evaluados` y `rechazos` | Una fila por registro evaluado y por registro inválido, respectivamente |
| Gold | `puntualidad_diaria` | Un resumen por fecha y línea con servicios realizados |
| Gold | `cancelaciones_por_linea` | Un resumen por línea |
| Gold | `calidad_por_lote` | Un resumen por lote de entrada |

El notebook convierte tipos con `TRY_CAST`, normaliza el estado y calcula el retraso a partir de las dos horas. Rechaza un ID vacío, una fecha prevista inválida o una salida realizada sin hora real. Un servicio cancelado debe tener la hora real vacía. Cuando hay varias incidencias en una fila, la vista muestra la primera regla incumplida. Los duplicados válidos siguen visibles en Bronze y cuentan en calidad como filas válidas de entrada.

`MERGE INTO` carga Bronze por lote y posición. En Silver, `ROW_NUMBER` reduce cada lote a una fila válida por ID antes del `MERGE`. Este actualiza solo si la versión entrante es mayor, e inserta los ID nuevos. Bronze conserva el contenido original de ambas cargas. Las tres vistas Gold consultan el estado vigente y sirven como conjuntos de consumo.

## Pruebas incluidas

| Comprobación | Resultado esperado |
|---|---|
| Lote 1 | 5 filas recibidas, 2 rechazadas y 3 servicios en Silver |
| Lote 2 | 5 filas recibidas, 1 rechazada y 4 servicios acumulados en Silver |
| Corrección B002 | Pasa de versión 1 y 9 minutos a versión 2 y 4 minutos |
| Reenvíos y duplicados | B001 conserva su versión y B005 aparece una sola vez |
| Reintento del lote 2 | Silver conserva las 4 filas y Bronze conserva las 10 |
| Puntualidad de la línea 283 el 1 de noviembre | 2 salidas puntuales de 2 realizadas |
| Cancelaciones de la línea 281 | 1 cancelación de 2 servicios programados |

Estos valores son expectativas del conjunto de prueba. Las celdas incluyen aserciones que se ejecutan en el workspace.

## Correspondencia con el enunciado

- **C · Ingesta, limpieza y transformación.** Dos lotes CSV identificables, lectura en Python, normalización y tipado en SQL, cálculo del retraso, agregaciones y comparación de resultados.
- **D · Delta Lake e ingesta incremental.** Arquitectura Bronze–Silver–Gold, claves de negocio, deduplicación, actualización por versión y reintento.
- **E · Calidad de datos.** Validaciones, vista de rechazos con trazabilidad y pruebas automáticas sobre resultados esperados.

## Entregables y resultados

- [Memoria técnica en PDF](docs/Memoria_DP750_Autobuses.pdf)
- [Presentación de defensa](docs/Defensa_DP750_Autobuses.pptx)

Las capturas de la ejecución en Databricks muestran cuatro servicios únicos, tres filas rechazadas y dos salidas puntuales de dos realizadas para la línea 283 el 1 de noviembre.

## Referencias

- [Databricks Free Edition y sus límites](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- [Importación de notebooks](https://docs.databricks.com/gcp/en/notebooks/notebook-export-import)
- [Sintaxis de MERGE INTO](https://docs.databricks.com/aws/en/sql/language-manual/delta-merge-into)
