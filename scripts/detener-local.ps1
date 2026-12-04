param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
& python (Join-Path $PSScriptRoot 'base_datos.py') respaldar
if ($LASTEXITCODE -ne 0) { throw 'No se detuvo el sistema porque no se pudo respaldar la base de datos.' }
& docker compose --env-file (Join-Path $repositoryRoot 'config/local.env') -f (Join-Path $repositoryRoot 'infraestructura/local/compose.yaml') stop
if ($LASTEXITCODE -ne 0) { throw 'No se pudo detener el sistema.' }
Write-Host 'Servicios detenidos; datos, respaldos y volumen conservados.'
