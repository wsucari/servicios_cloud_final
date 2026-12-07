param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
if (Test-Path -LiteralPath (Join-Path $repositoryRoot 'config/monitoreo/local.env')) {
    & python -B (Join-Path $PSScriptRoot 'monitoreo_local.py') detener
    if ($LASTEXITCODE -ne 0) { throw 'Falta respaldar/detener monitoreo.' }
}
$kubernetesNode = @(& docker ps --filter 'name=^/k3d-inudi-server-0$' --format '{{.ID}}')
if ($kubernetesNode.Count -gt 0) {
    & python -B (Join-Path $PSScriptRoot 'kubernetes_local.py') detener
    if ($LASTEXITCODE -ne 0) { throw 'No se detuvo PostgreSQL porque falta exportar/detener Kubernetes.' }
}
& python (Join-Path $PSScriptRoot 'base_datos.py') respaldar
if ($LASTEXITCODE -ne 0) { throw 'No se detuvo el sistema porque no se pudo respaldar la base de datos.' }
& docker compose --env-file (Join-Path $repositoryRoot 'config/local.env') -f (Join-Path $repositoryRoot 'infraestructura/local/compose.yaml') stop
if ($LASTEXITCODE -ne 0) { throw 'No se pudo detener el sistema.' }
& python -B (Join-Path $PSScriptRoot 'cuotas_local.py') respaldar
if ($LASTEXITCODE -ne 0) { throw 'Servicios detenidos; falta completar el archivo de discos acotados.' }
Write-Host 'Servicios detenidos; datos, respaldos y volumen conservados.'
