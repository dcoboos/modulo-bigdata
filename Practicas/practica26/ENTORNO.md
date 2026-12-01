# Entorno de ejecución de esta entrega

Los notebooks se ejecutan en Windows con Apache Spark 4.0.1, Java 17 y Python 3.11, usando `local[3]`. Este modo utiliza tres hilos en el equipo; no representa tres workers independientes. La configuración de Docker incluida permite reproducir el diseño de tres workers del enunciado.

Las versiones de Python están registradas en `requirements-local.lock.txt`. El entorno virtual `.venv` y las utilidades locales `.runtime` no se incluyen en Git. No se ha modificado la instalación global de Python ni las variables de entorno permanentes de Windows.

Para repetir la ejecución local, con el entorno `.venv` de esta carpeta:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ejecutar-local.ps1
```

Para reanudar desde un notebook concreto, por ejemplo el sexto:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ejecutar-local.ps1 -Desde 06
```

La generación del informe editable y la comprobación de sus esquemas se realizan con:

```powershell
.\.venv\Scripts\python.exe scripts\crear_powerbi.py
.\.venv\Scripts\python.exe scripts\validar_powerbi.py
```

Los notebooks admiten `NEBULA_BASE` para el directorio de datos. En Docker, su valor predeterminado es `/opt/datos/nebulaplay`. El script local lo configura en `datos/nebulaplay` de esta práctica y guarda el catálogo Derby en `datos/metastore_db`.

En Windows, el script usa el nombre corto de la ruta del almacén para evitar problemas con espacios en Hadoop. Las utilidades `winutils.exe` y `hadoop.dll` usadas por la ejecución local se descargaron del [proyecto cdarlint/winutils, Hadoop 3.3.6](https://github.com/cdarlint/winutils/tree/master/hadoop-3.3.6/bin). No son necesarias dentro de los contenedores Linux. Solo se añadieron al PATH del proceso de esta práctica.

El proyecto Power BI usa el formato PBIP/PBIR documentado por [Microsoft](https://learn.microsoft.com/power-bi/developer/projects/projects-report). Sus archivos se validan con los esquemas JSON públicos de Microsoft. El modelo importa los ocho CSV desde esta carpeta; si se mueve la entrega a otro equipo, hay que actualizar las rutas de Power Query.
