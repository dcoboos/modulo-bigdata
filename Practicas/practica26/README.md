# Práctica 26 · NébulaPlay

Solución preparada a partir del enunciado: seis notebooks con 56 celdas de código, clúster de tres workers, ejecución secuencial, validación de artefactos, medidas DAX y función de importación de Power Query.

**Estado real:** seis notebooks ejecutados con sus salidas reales, catálogo comprobado (6 tablas Bronze, 7 Silver, 7 Gold y 4 ML), ocho gráficos, CSV, modelo entrenado, métricas y conclusiones generados. La ejecución se hizo en Windows con Spark `local[3]`; la configuración Docker de tres workers queda incluida para reproducir el clúster del enunciado. Las cifras se han calculado ejecutando el código.

El informe final está en `Dashboard_NebulaPlay.pbix`, con los datos incrustados. El proyecto editable está en `powerbi/Dashboard_NebulaPlay.pbip`; sus tres páginas se han abierto y comprobado en Power BI Desktop. Las capturas JPG están en `powerbi/capturas`. El paquete `Practica26_NebulaPlay.zip` reúne los entregables y el código, sin el entorno virtual ni los datos raw. Consulta [ENTORNO.md](ENTORNO.md) para repetir la ejecución local.

Resultados: MRR de agosto de 2026 de **93.655,44 EUR**, **8.946 clientes activos**, AUC-ROC del GBT **0,843**, AUC-PR (integración de la curva en sklearn) **0,273** y **843 clientes de riesgo alto**. El evaluador PR de Spark devuelve aproximadamente **0,271**, por su método de integración. [CONCLUSIONES.md](CONCLUSIONES.md) contiene el análisis de la subida de precio y la propuesta de retención.

## Ejecutar

Instalar y arrancar Docker Desktop con contenedores Linux. Reservar memoria suficiente para tres executors de 1 GB, un driver de 2 GB y los servicios (se aconsejan al menos 8 GB disponibles para Docker). Desde PowerShell, en esta carpeta:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ejecutar.ps1
```

La opción Bypass solo afecta a ese proceso. El script construye la imagen, arranca los cinco contenedores, ejecuta cada notebook con kernel independiente, comprueba los resultados y crea `CONCLUSIONES.md` con cifras calculadas. El entrenamiento puede tardar varios minutos. La primera ejecución descarga las dependencias.

JupyterLab: http://localhost:8888/lab?token=spark · Spark: http://localhost:8080 · Aplicación activa: http://localhost:4040.

Se incluye Apache Spark 4.0.1 con Python 3.11 y Java 17 como entorno independiente; el enunciado usa una imagen de curso `spark-curso:4.1.4` que no está disponible aquí. La ejecución y las cifras deben verificarse en el entorno elegido. Se ha cambiado `_metadata.file_name` por `input_file_name()` para el linaje de ficheros en Apache Spark. Las demás celdas mantienen la lógica del enunciado, incluida la división temporal del test y la búsqueda aleatoria de validación interna.

Para usar el clúster del curso, copiar `notebooks/nebulaplay` a su carpeta de notebooks y ejecutar del 01 al 06 en orden. Los paquetes de `requirements.txt` deben estar instalados en la imagen de todos los nodos. Las rutas `/opt/datos` deben ser compartidas y el catálogo Hive persistente. Cerrar el kernel de cada notebook antes de abrir el siguiente: Derby admite una sola aplicación a la vez. No ejecutar el automatismo mientras otro notebook mantenga Spark abierto.

**La repetición regenera la zona raw y sobrescribe las tablas y el modelo de esta práctica.** Los archivos de esta carpeta están montados en `/workspace`; `datos` se monta en `/opt/datos` en todos los nodos. Para detener el clúster conservando los archivos: `docker compose down`.

## Entrega

Después de una ejecución correcta:

- `notebooks/nebulaplay/*.ipynb`: seis notebooks con salidas reales.
- `datos/nebulaplay/figuras/`: los ocho gráficos PNG.
- `datos/nebulaplay/modelos/metricas.json`: comparación de modelos.
- `datos/nebulaplay/modelos/churn_gbt/`: pipeline entrenado.
- `datos/nebulaplay/powerbi/`: siete CSV Gold y scoring de riesgo.
- `CONCLUSIONES.md`: párrafo para dirección, calculado con los CSV.
- `datos/nebulaplay/modelos/comparacion_precio.csv`: desglose de la estimación de la subida de precio.
- `datos/ejecucion.json`: estado y duración de cada notebook.

Las tres páginas de Power BI se describen en [la guía](powerbi/GUIA.md). El proyecto incluye las ocho tablas importadas y sus medidas; el archivo PBIX final se guarda en la raíz como `Dashboard_NebulaPlay.pbix`.

La comparación de precio estima el recargo de Estándar y el coste de las bajas por encima de la tasa de febrero, a ARPU constante. Es descriptiva: no identifica un efecto causal ni un retorno a largo plazo. El MRR del enunciado suma cobros OK; no es una reconstrucción contable de ingresos devengados. La suma de importes medios de clientes de riesgo es una referencia de exposición mensual, no una pérdida esperada.

## Regenerar notebooks desde el enunciado

Los notebooks ya están creados. Este comando los reconstruye y borra sus salidas:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\preparar-notebooks.ps1 -Enunciado 'C:\Users\danny\Downloads\practica-26-dengeki-senmetsusen.md'
```

La copia del enunciado está en `referencia/enunciado.md`. Sus imágenes relativas no venían adjuntas y no se han reproducido.
