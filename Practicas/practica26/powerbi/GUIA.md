# Dashboard_NebulaPlay

Los seis notebooks ya están ejecutados. El proyecto editable es `powerbi/Dashboard_NebulaPlay.pbip` y las tres capturas se encuentran en `powerbi/capturas/`. Esta guía permite reconstruir el informe o actualizarlo después de repetir el pipeline.

## Importación

En Power BI Desktop establecer la configuración regional del archivo en Inglés (Estados Unidos). Los CSV contienen fechas ISO, comas como separador y punto decimal. Están en `datos/nebulaplay/powerbi/`.

Crear una consulta en blanco `CargarCSV`, abrir el editor avanzado y pegar [importar.pq](importar.pq). La función ya incluye la ruta de esta práctica; actualizarla si se mueve. Crear ocho consultas en blanco con las siguientes expresiones y nombres:

| Nombre | Expresión |
| --- | --- |
| kpi_mensual | `= CargarCSV("kpi_mensual")` |
| kpi_pais_plan | `= CargarCSV("kpi_pais_plan")` |
| engagement | `= CargarCSV("engagement")` |
| ranking_contenidos | `= CargarCSV("ranking_contenidos")` |
| bajas_detalle | `= CargarCSV("bajas_detalle")` |
| cohortes_retencion | `= CargarCSV("cohortes_retencion")` |
| soporte | `= CargarCSV("soporte")` |
| riesgo_churn | `= CargarCSV("riesgo_churn")` |

Desactivar la carga de la función. Cerrar y aplicar. Crear una a una las siete medidas de [medidas.dax](medidas.dax) en las tablas indicadas por los comentarios. Porcentajes: dos medidas con `%`; moneda EUR: MRR, ARPU y MRR en riesgo.

Las tablas son agregados con distintos niveles de detalle. Evitar relaciones automáticas entre ellas. Con el esquema del enunciado, el filtro de plan de la primera página afecta a los gráficos de `kpi_pais_plan`; las tarjetas globales mantienen el total de la plataforma. Etiquetar el filtro como «Plan (MRR y ARPU)» para que su alcance sea claro.

## Página 1 · Negocio

Lienzo 16:9. Encabezado azul oscuro, fondo claro y EUR en títulos monetarios. Usar azul para ingresos y rojo para bajas.

| Visual | Campos |
| --- | --- |
| Cuatro tarjetas superiores | MRR último mes; Clientes activos; MRR vs año anterior %; Churn medio % |
| Columnas agrupadas y líneas | X: kpi_mensual.mes; columnas: altas y bajas; línea en eje secundario: tasa_churn_pct |
| Áreas apiladas | X: kpi_pais_plan.mes; Y: mrr_eur; leyenda: pais |
| Líneas | X: kpi_pais_plan.mes; Y: ARPU; leyenda: plan |
| Anillos | Leyenda: bajas_detalle.motivo_baja; valor: suma de bajas |
| Segmentación | kpi_pais_plan.plan |

Usar el campo fecha directamente, sin jerarquía automática. Añadir anotaciones «Octubre 2025: estreno El último Faro» y «Marzo 2026: subida Estándar». Captura: `01_negocio.jpg`.

## Página 2 · Contenido y soporte

| Visual | Campos |
| --- | --- |
| Barras agrupadas | Y: ranking_contenidos.titulo; X: horas; leyenda: origen; filtro Top 10 títulos por suma de horas |
| Barras apiladas 100 % | Y: engagement.tipo; X: suma de horas; leyenda: dispositivo |
| Matriz | Filas: cohortes_retencion.cohorte sin jerarquía; columnas: meses_desde_alta; valor: promedio de pct_retencion; fondo rojo a verde |
| Líneas | X: soporte.mes; Y: promedio de satisfaccion_media; leyenda: categoria |
| Tarjeta | ranking_contenidos.horas; filtro del visual: ranking_global = 1 |

El promedio de satisfacción reproduce el agregado del enunciado; no es una media ponderada por tickets valorados cuando se agrupan varios meses. Captura: `02_contenido_soporte.jpg`.

## Página 3 · Riesgo de baja

Todos los visuales usan `riesgo_churn`.

| Visual | Campos |
| --- | --- |
| Dos tarjetas | Clientes en riesgo alto; MRR en riesgo alto |
| Columnas apiladas | X: pais; Y: recuento de cliente_id; leyenda: segmento_riesgo |
| Barras | Y: plan_actual; X: promedio de prob_baja |
| Dispersión | X: horas_30d; Y: prob_baja; leyenda: segmento_riesgo; detalle o Valores: cliente_id |
| Tabla de llamadas | cliente_id, pais, plan_actual, dias_desde_ultima_sesion, pagos_fallidos_90d, prob_baja; filtro del visual: segmento_riesgo = Alto; ordenar prob_baja descendente |

Colores de riesgo: Alto rojo, Medio ámbar y Bajo verde. Añadir texto: «Puntuación sin calibrar. Alto = 10 % de mayor riesgo; Medio = siguiente 20 %. No representa una probabilidad real de baja». Las fronteras pueden variar ligeramente por empates. Captura: `03_riesgo_baja.jpg`.

## Comprobación antes de entregar

Actualizar los datos. Comparar el MRR y los activos de la primera página con la última fila cronológica de `kpi_mensual.csv`; contar los clientes Alto en `riesgo_churn.csv`; comprobar que la lista está ordenada. Guardar el PBIX y capturar cada página completa. Las cifras del enunciado son orientativas: usar los resultados ejecutados.
