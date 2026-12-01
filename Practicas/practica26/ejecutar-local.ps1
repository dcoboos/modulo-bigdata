param([string]$Desde = '01')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:JAVA_HOME = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
$env:PYSPARK_PYTHON = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$env:PYSPARK_DRIVER_PYTHON = $env:PYSPARK_PYTHON
$env:PYTHONIOENCODING = 'utf-8'
$env:SPARK_LOCAL_IP = '127.0.0.1'
$env:NEBULA_BASE = (Join-Path $PSScriptRoot 'datos\nebulaplay').Replace('\','/')
$env:NEBULA_DESDE = $Desde
$env:HADOOP_HOME = Join-Path $PSScriptRoot '.runtime\hadoop'
$env:PATH = "$env:HADOOP_HOME\bin;$env:JAVA_HOME\bin;$env:PATH"
$conf = Join-Path $PSScriptRoot '.runtime\conf'
[IO.Directory]::CreateDirectory($conf) | Out-Null
[IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot 'datos\warehouse')) | Out-Null
$fs = New-Object -ComObject Scripting.FileSystemObject
$shortRoot = $fs.GetFolder($PSScriptRoot).ShortPath
$warehouse = ($shortRoot + '\datos\warehouse').Replace('\','/')
$env:SPARK_HOME = Join-Path $shortRoot '.venv\Lib\site-packages\pyspark'
$env:PYSPARK_PYTHON = Join-Path $shortRoot '.venv\Scripts\python.exe'
$env:PYSPARK_DRIVER_PYTHON = $env:PYSPARK_PYTHON
$metastore = (Join-Path $PSScriptRoot 'datos\metastore_db').Replace('\','/')
$config = @"
spark.master local[3]
spark.driver.host 127.0.0.1
spark.driver.bindAddress 127.0.0.1
spark.driver.memory 3g
spark.sql.shuffle.partitions 12
spark.sql.warehouse.dir $warehouse
spark.hadoop.javax.jdo.option.ConnectionURL jdbc:derby:;databaseName=$metastore;create=true
spark.sql.session.timeZone UTC
"@
[IO.File]::WriteAllText((Join-Path $conf 'spark-defaults.conf'), $config, (New-Object Text.UTF8Encoding($false)))
$env:SPARK_CONF_DIR = $conf
& $env:PYSPARK_PYTHON scripts/ejecutar.py
if ($LASTEXITCODE -ne 0) { throw 'Falló un notebook; se ha conservado su salida de error.' }
& $env:PYSPARK_PYTHON scripts/verificar.py
if ($LASTEXITCODE -ne 0) { throw 'Falló la comprobación de entregables.' }
& $env:PYSPARK_PYTHON scripts/conclusiones.py
if ($LASTEXITCODE -ne 0) { throw 'Falló la generación de conclusiones.' }
