$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Es necesario instalar Docker Desktop con contenedores Linux y arrancarlo.' }
docker compose build
if ($LASTEXITCODE -ne 0) { throw 'No se pudo construir la imagen.' }
docker compose up -d
if ($LASTEXITCODE -ne 0) { throw 'No se pudo arrancar el clúster.' }
docker compose exec -T jupyter python scripts/ejecutar.py
if ($LASTEXITCODE -ne 0) { throw 'Falló un notebook. Revisa sus salidas y datos/ejecucion.json.' }
docker compose exec -T jupyter python scripts/verificar.py
if ($LASTEXITCODE -ne 0) { throw 'La verificación de entregables falló.' }
docker compose exec -T jupyter python scripts/conclusiones.py
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron generar las conclusiones.' }
