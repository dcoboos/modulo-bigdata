param([string]$Enunciado = 'C:\Users\danny\Downloads\practica-26-dengeki-senmetsusen.md')
$ErrorActionPreference = 'Stop'
if (-not $PSScriptRoot) { $PSScriptRoot = (Get-Location).Path }
$utf8 = New-Object System.Text.UTF8Encoding($false)
$texto = [IO.File]::ReadAllText($Enunciado, $utf8).Replace("`r`n", "`n")
$destino = Join-Path $PSScriptRoot 'notebooks\nebulaplay'
[IO.Directory]::CreateDirectory($destino) | Out-Null
$inicios = [regex]::Matches($texto, '### Paso \d\.1 · Notebook `(\d{2}_[^`]+\.ipynb)`')
if ($inicios.Count -ne 6) { throw 'Se esperaban exactamente seis notebooks en el enunciado.' }
for ($i = 0; $i -lt $inicios.Count; $i++) {
    $nombre = $inicios[$i].Groups[1].Value
    $fin = if ($i + 1 -lt $inicios.Count) { $inicios[$i+1].Index } else { $texto.IndexOf('### Paso 8.1') }
    $seccion = $texto.Substring($inicios[$i].Index, $fin - $inicios[$i].Index)
    $bloques = [regex]::Matches($seccion, '(?ms)^\*\*Celda (\d+) — (.*?)\*\*.*?^```python\n(.*?)^```')
    $celdas = [Collections.Generic.List[object]]::new()
    $celdas.Add(@{cell_type='markdown'; metadata=@{}; source=@("# $($nombre.Replace('.ipynb',''))`n", "Práctica 26 · NébulaPlay. Ejecutar en orden; cerrar el kernel antes del siguiente notebook. Las salidas se generan al ejecutar, no se copian del enunciado.")})
    foreach ($b in $bloques) {
        $codigo = $b.Groups[3].Value
        # Apache Spark OSS ofrece input_file_name; _metadata.file_name no es portable.
        $codigo = $codigo.Replace('F.col("_metadata.file_name")', 'F.input_file_name()')
        $codigo = $codigo.Replace('Path("/opt/datos/nebulaplay")', 'Path(os.environ.get("NEBULA_BASE", "/opt/datos/nebulaplay"))')
        $codigo = $codigo.Replace('BASE = "/opt/datos/nebulaplay"', 'BASE = os.environ.get("NEBULA_BASE", "/opt/datos/nebulaplay")')
        if ($b.Groups[1].Value -eq '1') { $codigo = "import os`n" + $codigo }
        $celdas.Add(@{cell_type='markdown'; metadata=@{}; source=@("## Celda $($b.Groups[1].Value) · $($b.Groups[2].Value)")})
        $celdas.Add(@{cell_type='code'; metadata=@{}; execution_count=$null; outputs=@(); source=@($codigo)})
    }
    $esperadas = @(8,7,9,10,9,13)[$i]
    if ($bloques.Count -ne $esperadas) { throw "$nombre contiene $($bloques.Count) celdas; se esperaban $esperadas" }
    foreach ($celda in $celdas) { $celda['id'] = [guid]::NewGuid().ToString('N').Substring(0,12) }
    $nb = @{nbformat=4; nbformat_minor=5; metadata=@{kernelspec=@{display_name='Python 3 (ipykernel)';language='python';name='python3'};language_info=@{name='python';version='3.11'}};cells=$celdas.ToArray()}
    [IO.File]::WriteAllText((Join-Path $destino $nombre), ($nb | ConvertTo-Json -Depth 100), $utf8)
    Write-Output "$nombre : $($bloques.Count) celdas de código"
}
# Copia del enunciado para consultar las indicaciones del dashboard.
[IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot 'referencia')) | Out-Null
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'referencia\enunciado.md'), $texto, $utf8)
