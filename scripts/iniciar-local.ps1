param([switch]$SinReconstruir)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$composeArguments = @('compose', '--env-file', (Join-Path $repositoryRoot 'config/local.env'), '-f', (Join-Path $repositoryRoot 'infraestructura/local/compose.yaml'))

& docker info --format '{{.ServerVersion}}' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Inicia Docker Desktop antes de ejecutar este script.' }
$kubernetesNode = @(& docker ps --filter 'name=^/k3d-inudi-server-0$' --format '{{.ID}}')
if ($kubernetesNode.Count -gt 0) { throw 'Kubernetes usa el puerto local. Ejecuta python -B scripts/kubernetes_local.py detener antes de volver a Compose.' }

& python -B (Join-Path $PSScriptRoot 'cuotas_local.py') preparar
if ($LASTEXITCODE -ne 0) { throw 'No se prepararon los discos con cuotas.' }
$emptyCode = "import sys; sys.path.insert(0,sys.argv[1]); import cuotas_local as q; print('vacio' if q.vacio('postgres') else 'datos')"
$volumeState = & python -B -c $emptyCode $PSScriptRoot
if ($LASTEXITCODE -ne 0) { throw 'No se pudo verificar el disco PostgreSQL.' }

New-Item -ItemType Directory -Force -Path (Join-Path $repositoryRoot 'datos/logs') | Out-Null
& docker @composeArguments up -d --wait postgres
if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL no pudo iniciar.' }

if ($volumeState -eq 'vacio' -and (Test-Path -LiteralPath (Join-Path $repositoryRoot 'datos/respaldos/ultimo.json'))) {
    $databaseName = ((Get-Content -LiteralPath (Join-Path $repositoryRoot 'config/local.env') | Where-Object { $_ -match '^POSTGRES_DB=' }) -split '=', 2)[1]
    & python (Join-Path $PSScriptRoot 'base_datos.py') restaurar --destino $databaseName --reemplazar
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo restaurar el respaldo. La API no se inicio.' }
}

& python -B (Join-Path $PSScriptRoot 'migrar_base_datos.py')
if ($LASTEXITCODE -ne 0) { throw 'No se pudo actualizar el esquema. No se actualizo la API.' }

if ($SinReconstruir) {
    & docker @composeArguments up -d --no-build --wait api
} else {
    & docker @composeArguments up -d --build --wait api
}
if ($LASTEXITCODE -ne 0) { throw 'La API no pudo iniciar. Revisar los logs de Compose.' }
& python (Join-Path $PSScriptRoot 'base_datos.py') respaldar
if ($LASTEXITCODE -ne 0) { throw 'La API inicio pero falta completar su respaldo.' }
Write-Host 'Sistema preparado: http://127.0.0.1:8010/. Consultar API_PORT en config/local.env.'
